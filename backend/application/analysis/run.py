"""One analysis of one contract: M1 ingest -> M3 detect -> M4 legal basis -> M6 explain, recorded in runs/<id>.json.

    rid = create(data, filename)    # saves the upload, status "queued"
    analyze(rid)                    # runs every stage (the API does this in the background)
    load(rid)                       # the record

The record is rewritten after every stage, so a poller sees progress and a failed run keeps what it had:
  {"id", "created", "status": queued | running | done | failed, "stage", "error": {code, message} | null,
   "warnings": [{stage, message}], "document", "findings", "bases", "items", "calls": {stage: [...]}, "versions",
   "stage_seconds": {stage: wall seconds}, "seconds" (whole run, when done)}
A run fails when the file cannot be read (IngestError, with its code) or detection gets nothing readable from the
model; a failed legal-basis or explanation call is a warning on that item. Runs go one at a time: the local model
serves one request at a time and embedded Qdrant allows one user per process, so later ones wait as "queued".

RUNS_DIR (env) moves the records; default backend/runs (git-ignored).
"""
from __future__ import annotations

import dataclasses
import datetime
import hashlib
import json
import logging
import os
import re
import shutil
import sqlite3
import subprocess
import threading
import time
import uuid
from contextlib import contextmanager
from pathlib import Path

from application.adapters import free_smoke, llm, smoke_budget
from application.analysis import privacy
from application.modules.detection import pipeline as detection, whole_doc
from application.modules.explain import explain as m6
from application.modules.ingestion.ingest import IngestError, RUN_SCRATCH, ingest
from application.modules.legal_basis import basis as m4
from application.modules.taxonomy import taxonomy

log = logging.getLogger(__name__)
BACKEND = Path(__file__).resolve().parents[2]
RUNS_DIR = Path(os.environ.get("RUNS_DIR") or BACKEND / "runs")
TASKS = ("structure_fallback", "detect", "legal_pick", "explain")
PROMPTS = {"detect": whole_doc.PROMPT, "detect_fix": whole_doc.FIX, "legal_pick": m4.PROMPT, "explain": m6.PROMPT}
_ID = re.compile(r"[0-9a-f]{12}")
_one_at_a_time = threading.Lock()
_storage = threading.RLock()
ACTIVE = {"queued", "running"}
TERMINAL = {"done", "failed"}
ARTIFACTS = (".upload", ".upload.tmp", ".tmp", ".json.tmp", ".short-term-context.json",
             ".short-term-context.tmp", ".short-term-context.json.tmp", ".scratch")


class UnknownRun(KeyError):
    pass


class ActiveRun(Exception):
    pass


def _now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def _path(rid: str) -> Path:
    if not _ID.fullmatch(rid or ""):          # ids come from URLs: never let one name another file
        raise UnknownRun(rid)
    return RUNS_DIR.resolve() / f"{rid}.json"


def _retry_locked(operation):
    for attempt in range(4):
        try:
            return operation()
        except PermissionError:
            if attempt == 3:
                raise
            time.sleep(0.05 * (attempt + 1))


def _atomic_write(path: Path, data: bytes) -> None:
    with _storage:
        temporary = path.with_suffix(path.suffix + ".tmp")
        fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600)
        try:
            with os.fdopen(fd, "wb") as stream:
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
            _retry_locked(lambda: temporary.replace(path))
        finally:
            _retry_locked(lambda: temporary.unlink(missing_ok=True))


def _save(rec: dict) -> None:
    _atomic_write(_path(rec["id"]), json.dumps(rec, ensure_ascii=False, indent=1, default=str).encode("utf-8"))


def load(rid: str) -> dict:
    with _storage:
        path = _path(rid)
        if path.is_symlink() or not path.is_file():
            raise UnknownRun(rid)
        record = json.loads(_retry_locked(lambda: path.read_text(encoding="utf-8")))
        if not isinstance(record, dict) or record.get("id") != rid:
            raise ValueError("Run record does not match its storage ID")
        return record


def create(data: bytes, filename: str, *, external_providers: tuple[str, ...] = ()) -> str:
    version_info = versions()
    with _storage:
        RUNS_DIR.mkdir(parents=True, exist_ok=True, mode=0o700)
        rid = uuid.uuid4().hex[:12]
        path = _path(rid)
        smoke_record = {}
        if smoke_budget.enabled():
            if privacy.trace_mode() != "metadata":
                raise smoke_budget.BudgetError("Release smoke requires metadata-only tracing.")
            if free_smoke.enabled():
                if external_providers != ("OpenRouter",):
                    raise smoke_budget.BudgetError("Free smoke requires OpenRouter processing consent.")
                limit, day = free_smoke.quota()
                try:
                    config = llm.load_config()
                    for task in TASKS:
                        _, profile = llm.profile_for(task, config)
                        llm.validate_free_profile(profile)
                        llm.connection(profile)
                except llm.LLMError:
                    raise smoke_budget.BudgetError("Free smoke profile or credentials are unavailable.") from None
                tag = free_smoke.verify_route(llm._OPENER)
                smoke_budget.claim_ledger(path.parent / free_smoke.LEDGER_NAME, rid)
                smoke_record["free_smoke"] = {"provider": tag, "limit": limit, "utc_date": day}
            else:
                smoke_budget.claim(path.parent / smoke_budget.LEDGER_NAME, rid)
                smoke_record["release_smoke"] = True
        filename = re.split(r"[/\\]", filename or "upload")[-1]
        filename = "".join(ch for ch in filename if ch.isprintable())[:200] or "upload"
        try:
            _save({"id": rid, "created": _now(), "filename": filename, "privacy_policy": 1,
                   "external_providers": external_providers,
                   **smoke_record,
                   "status": "queued", "stage": None, "error": None, "warnings": [], "document": None, "findings": [],
                   "bases": [], "items": [], "calls": {}, "stage_seconds": {}, "versions": version_info})
            _atomic_write(path.with_suffix(".upload"), data)
        except OSError:
            try:
                _remove_artifacts(path)
                _remove(path)
            except OSError:
                log.warning("run %s: failed upload needs storage cleanup", rid)
                if path.is_file():
                    rec = load(rid)
                    rec.update(status="failed", finished_at=_now(),
                               error={"code": "storage_error", "message": "The upload could not be stored."})
                    _save(rec)
            raise
    log.info("run %s: queued (%d bytes)", rid, len(data))
    return rid


def _remove(path: Path) -> None:
    if path.is_symlink():
        _retry_locked(lambda: path.unlink(missing_ok=True))
    elif path.suffix == ".scratch" and path.is_dir():
        if path.resolve() != path:
            raise OSError("Unexpected run scratch path")
        _retry_locked(lambda: shutil.rmtree(path))
    else:
        _retry_locked(lambda: path.unlink(missing_ok=True))


def _remove_artifacts(path: Path, suffixes=ARTIFACTS) -> None:
    for suffix in suffixes:
        _remove(path.with_suffix(suffix))


def delete(rid: str) -> None:
    """Delete terminal run artifacts first, keeping the record as a retry marker on partial failure."""
    with _storage:
        try:
            rec = load(rid)
        except UnknownRun:
            return                              # repeated deletion is idempotent
        if rec["status"] not in TERMINAL:
            raise ActiveRun(rid)
        path = _path(rid)
        _remove_artifacts(path)
        _remove(path)
    log.info("run %s: deleted", rid)


def recover() -> None:
    """Mark jobs stranded by a prior process as failed. Never replay uploads to a model."""
    with _storage:
        for temporary in RUNS_DIR.glob("*.json.tmp"):
            record_name = temporary.name.removesuffix(".tmp")
            if _ID.fullmatch(Path(record_name).stem) and not temporary.with_name(record_name).exists():
                try:
                    _remove(temporary.parent.resolve() / temporary.name)
                except OSError:
                    log.warning("An unpublished run record requires storage cleanup")
        for path in RUNS_DIR.glob("*.json"):
            if not _ID.fullmatch(path.stem):
                continue
            active = False
            try:
                rec = load(path.stem)
                active = rec["status"] in ACTIVE
                if active:
                    _remove_artifacts(_path(path.stem), (".tmp", ".json.tmp"))
                    rec.update(status="failed", finished_at=_now(),
                               error={"code": "interrupted", "message": "Analysis was interrupted. Upload again to retry."})
                    _save(rec)
                    active = False
                    log.info("run %s: recovered as interrupted", path.stem)
                _remove_artifacts(_path(path.stem), (".upload.tmp", ".short-term-context.tmp",
                                                       ".short-term-context.json.tmp", ".scratch"))
            except (OSError, ValueError, KeyError):
                if active:
                    raise RuntimeError("An interrupted run could not be recovered. Check run storage.") from None
                log.warning("run %s: startup recovery could not finish", path.stem)


def expire(days: int) -> None:
    if not days:
        return
    cutoff = time.time() - days * 86400
    with _storage:
        for path in RUNS_DIR.glob("*.json"):
            if not _ID.fullmatch(path.stem):
                continue
            try:
                rec = load(path.stem)
                if rec["status"] in TERMINAL:
                    finished = rec.get("finished_at")
                    end = datetime.datetime.fromisoformat(finished).timestamp() if finished else path.stat().st_mtime
                    if end <= cutoff:
                        delete(path.stem)
            except (OSError, ValueError, KeyError):
                log.warning("run %s: expiration could not finish", path.stem)


@contextmanager
def storage_owner():
    """One serving process per run directory, including across Docker or Uvicorn restarts."""
    RUNS_DIR.mkdir(parents=True, exist_ok=True, mode=0o700)
    lock_path = RUNS_DIR.resolve() / ".worker.lock"
    if lock_path.is_symlink():
        raise OSError("Invalid worker lock")
    with lock_path.open("a+b") as lock:
        try:
            if os.name == "nt":
                import msvcrt
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise RuntimeError("Run storage is already in use or could not be locked.") from None
        yield


def versions() -> dict:
    """What produced a result, to compare runs later: code, prompts, taxonomy, and the model behind each task."""
    def git(*args):
        try:
            r = subprocess.run(["git", *args], cwd=BACKEND, capture_output=True, text=True, timeout=5)
            return r.stdout.strip() if r.returncode == 0 else None
        except OSError:
            return None
    models = {}
    for t in TASKS:
        try:
            name, prof = llm.profile_for(t)
            models[t] = {"profile": name, "model": prof.get("model")}
        except llm.LLMError:
            models[t] = {"error": "Model profile unavailable."}
    tax = taxonomy.DEFAULT_JSON
    return {"commit": git("rev-parse", "--short", "HEAD"), "dirty": bool(git("status", "--porcelain", "--", ".")),
            "prompts": {k: hashlib.sha256(v.encode()).hexdigest()[:12] for k, v in PROMPTS.items()},
            "taxonomy": hashlib.sha256(tax.read_bytes()).hexdigest()[:12] if tax.exists() else None,
            "models": models}


def usage(calls: dict) -> dict:
    """Tokens and cost per stage and in total, from the usage each provider returned. "cost" (USD) is there only
    when the provider reports it (OpenRouter with usage.include); local servers report tokens only."""
    out, total = {}, {"calls": 0, "prompt_tokens": 0, "completion_tokens": 0, "cost": None}
    for stage, cs in calls.items():
        s = {"calls": len(cs), "prompt_tokens": 0, "completion_tokens": 0, "cost": None}
        for c in cs:
            u = c.get("usage") or {}
            s["prompt_tokens"] += u.get("prompt_tokens") or 0
            s["completion_tokens"] += u.get("completion_tokens") or 0
            if isinstance(u.get("cost"), (int, float)):
                s["cost"] = (s["cost"] or 0) + u["cost"]
        out[stage] = s
        for k in ("calls", "prompt_tokens", "completion_tokens"):
            total[k] += s[k]
        if s["cost"] is not None:
            total["cost"] = (total["cost"] or 0) + s["cost"]
    return {**out, "total": total}


def _document(doc) -> dict:
    d = dataclasses.asdict(doc)
    d.pop("raw", None)                        # extraction/structure metadata: only for debugging ingest
    d.pop("blocks", None)
    return d


def analyze(rid: str) -> dict:
    """Run every stage of a queued run; never raises (a failure is recorded in the run)."""
    with _one_at_a_time:
        rec = load(rid)
        if rec["status"] != "queued":
            return rec
        mode = privacy.trace_mode()
        t0 = time.monotonic()
        rec["status"] = "running"
        rec["stage_seconds"] = {}
        ts = time.monotonic()

        def lap():
            nonlocal ts
            if rec["stage"]:
                rec["stage_seconds"][rec["stage"]] = round(time.monotonic() - ts, 1)
            ts = time.monotonic()

        def stage(name):
            lap()
            rec["stage"] = name
            rec["usage"] = usage(rec["calls"])
            _save(rec)
            log.info("run %s: %s", rid, name)

        def warn(stage_name, messages):
            rec["warnings"] += [{"stage": stage_name, "message": m} for m in messages]

        def fail(code, message):
            lap()
            rec.update(status="failed", finished_at=_now(), error={"code": code, "message": message},
                       usage=usage(rec["calls"]))
            _save(rec)
            log.warning("run %s failed at %s: %s", rid, rec["stage"], code)
            return rec

        def attempts(stage_name, calls):
            rec["calls"][stage_name] = calls if mode == "full" else [privacy.attempt_metadata(call) for call in calls]

        path = _path(rid)
        authorized = llm.ALLOWED_REMOTE_PROVIDERS.set(tuple(rec.get("external_providers", ())))
        smoke_lease = smoke_budget.RUN.set(
            (path.parent / smoke_budget.LEDGER_NAME, rid) if rec.get("release_smoke") else None
        )
        free = rec.get("free_smoke")
        free_lease = free_smoke.RUN.set(
            (path.parent / free_smoke.LEDGER_NAME, rid, free["provider"], free["limit"], free["utc_date"])
            if free else None
        )
        try:
            stage("ingest")
            upload = path.with_suffix(".upload")
            if upload.is_symlink():
                return fail("storage_error", "Stored upload is unavailable.")
            token = RUN_SCRATCH.set(path.with_suffix(".scratch"))
            try:
                doc = ingest(upload.read_bytes(), rec["filename"])
            except IngestError as e:
                messages = {
                    "encrypted": "Remove document password protection and upload again.",
                    "unsupported_type": "Use a supported contract file.",
                    "no_text": "No usable contract text was found. Upload a file with a readable text layer.",
                    "conversion_failed": "The document could not be read. Check the file and conversion tools.",
                }
                return fail(e.reason, messages.get(e.reason, "The document could not be read."))
            finally:
                RUN_SCRATCH.reset(token)
                try:
                    _remove(path.with_suffix(".scratch"))
                except OSError:
                    log.warning("run %s: temporary conversion files require cleanup", rid)
            rec["document"] = _document(doc)
            warn("ingest", doc.warnings)

            stage("detect")
            try:
                det = detection.run(doc)
            except llm.ProviderUnavailable:
                return fail("provider_unavailable", "Model configuration or credentials are unavailable.")
            except llm.LLMError:
                return fail("llm_error", "The model service could not complete risk detection.")
            attempts("detect", det["attempts"])
            warn("detect", det["warnings"])
            if det["error"]:
                return fail("detection_failed", "The model returned no usable detection result.")
            rec["findings"] = [dataclasses.asdict(f) for f in det["findings"]]
            rec["detection_incomplete"] = det.get("incomplete", False)

            stage("legal_basis")
            try:
                bases = m4.attach(det["findings"])
            except sqlite3.Error:
                log.warning("run %s: legal KB unavailable", rid)
                bases = {"items": [{"code": f.code, "basis": [], "candidates": [], "warnings": [], "attempt": None,
                                    "grounding_issues": ["knowledge_base_unavailable"]}
                                   for f in det["findings"]],
                         "warnings": ["Legal KB unavailable; no verified citations attached."]}
            rec["citation_policy"] = m4.provenance.POLICY
            rec["bases"] = [{**{k: v for k, v in b.items() if k != "attempt"},
                             "basis": [dataclasses.asdict(x) for x in b["basis"]]} for b in bases["items"]]
            attempts("legal_pick", [b["attempt"] for b in bases["items"] if b["attempt"]])
            warn("legal_basis", bases["warnings"] + [w for b in bases["items"] for w in b["warnings"]])

            stage("explain")
            explain_options = {"verified_citations": True}
            if free:
                explain_options["prioritize_supported"] = True
            if m6.packet_context.enabled() or m6.packet_context.release_enabled():
                explain_options["context_run_id"] = rid
            context_traces = []
            if mode != "off" and (m6.packet_context.short_term_enabled() or m6.packet_context.release_enabled()):
                explain_options["context_traces"] = context_traces
            ex = m6.explain(doc, det["findings"], bases["items"], **explain_options)
            if context_traces:
                try:
                    traces = context_traces if mode == "full" else [privacy.trace_metadata(t) for t in context_traces]
                    _atomic_write(path.with_suffix(".short-term-context.json"),
                                  json.dumps(traces, ensure_ascii=False, indent=2).encode("utf-8"))
                except OSError:
                    log.warning("run %s: could not save short-term context trace", rid)
            tax = taxonomy.load()
            rec["items"] = [{**dataclasses.asdict(it),
                             "risks": [{"code": c, "name": tax.by_code[c].name, "severity": tax.by_code[c].severity,
                                        "party": tax.by_code[c].party, "consequences": tax.by_code[c].consequences}
                                       for c in it.codes],
                             "basis": [{**dataclasses.asdict(b), "label": b.label} for b in it.basis]}
                            for it in ex["items"]]
            attempts("explain", ex["attempts"])
            warn("explain", ex["warnings"] + [w for it in ex["items"] for w in it.warnings])

            lap()
            rec.update(status="done", stage=None, finished_at=_now(), seconds=round(time.monotonic() - t0),
                       usage=usage(rec["calls"]))
            _save(rec)
            cost = rec["usage"]["total"]["cost"]
            log.info("run %s: done, %d items, %d warnings, %ds (%s), %d calls%s", rid, len(rec["items"]),
                     len(rec["warnings"]), rec["seconds"],
                     ", ".join(f"{k} {v}s" for k, v in rec["stage_seconds"].items()), rec["usage"]["total"]["calls"],
                     f", cost ${cost:.4f}" if cost is not None else "")
            return rec
        except Exception as e:              # a bug must still end the run, or the poller waits forever
            log.error("run %s: unexpected %s", rid, type(e).__name__)
            return fail("internal", "Analysis could not finish. Check service availability and try again.")
        finally:
            llm.ALLOWED_REMOTE_PROVIDERS.reset(authorized)
            smoke_budget.RUN.reset(smoke_lease)
            free_smoke.RUN.reset(free_lease)
