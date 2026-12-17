"""POST /analyses (a contract file) -> 201 {"id", "status"}; GET /analyses/{id} -> the run record (poll it).

The analysis runs in the background in this process (application.analysis.run); see orch_api.mmd.
"""
from __future__ import annotations

import sqlite3
import zipfile
from contextlib import closing
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, HTTPException, Request, Response
from fastapi.responses import FileResponse
from starlette.concurrency import run_in_threadpool
from starlette.datastructures import UploadFile
from starlette.formparsers import MultiPartException, MultiPartParser
from starlette.requests import ClientDisconnect

from application.adapters import free_smoke, llm, smoke_budget
from application.analysis import privacy, run
from application.modules.ingestion.ingest import IngestError, validate_upload
from application.modules.legal_basis import basis, provenance

router = APIRouter(prefix="/analyses", tags=["analyses"])
demo = APIRouter()
DEMO_PAGE = Path(__file__).with_name("demo.html")
MULTIPART_OVERHEAD = 64 * 1024
NO_STORE = {"Cache-Control": "no-store", "Referrer-Policy": "no-referrer"}


class UploadTooLarge(MultiPartException):
    pass


async def bounded_body(request: Request, limit: int):
    size = 0
    async for chunk in request.stream():
        size += len(chunk)
        if size > limit:
            raise UploadTooLarge("Upload exceeds the configured limit.")
        yield chunk


@demo.get("/privacy")
def processing_info(response: Response) -> dict:
    response.headers.update(NO_STORE)
    providers = {}
    available = True
    try:
        config = llm.load_config()
        for task in run.TASKS:
            _, profile = llm.profile_for(task, config)
            _, _, name, external = llm.connection(profile, require_credentials=False)
            providers[name] = external
            try:
                llm.connection(profile)
            except llm.ProviderUnavailable:
                available = False
    except llm.LLMError:
        available = False
    return {"providers": [{"name": name, "external": external} for name, external in sorted(providers.items())],
            "available": available, "upload_max_bytes": privacy.upload_limit(),
            "retention_days": privacy.retention_days(), "trace_mode": privacy.trace_mode()}


@demo.get("/demo", include_in_schema=False)
def demo_page() -> FileResponse:
    """A one-file demo UI (upload, progress, result) until the real frontend exists; /demo?id=<run> reopens a run."""
    return FileResponse(DEMO_PAGE, headers=NO_STORE)


@router.post("", status_code=201, openapi_extra={"requestBody": {"required": True, "content": {
    "multipart/form-data": {"schema": {"type": "object", "required": ["file"],
                                       "properties": {"file": {"type": "string", "format": "binary"}}}}
}}})
async def create_analysis(request: Request, response: Response, background: BackgroundTasks) -> dict:
    limit = privacy.upload_limit()
    body_limit = limit + MULTIPART_OVERHEAD
    length = request.headers.get("content-length")
    content_type = request.headers.get("content-type", "").split(";", 1)[0].strip().lower()
    if content_type != "multipart/form-data":
        raise HTTPException(415, "Send a multipart upload containing one contract file.")
    try:
        if length is not None and int(length) > body_limit:
            raise UploadTooLarge("Upload exceeds the configured limit.")
        parser = MultiPartParser(request.headers, bounded_body(request, body_limit), max_files=1, max_fields=0)
        form = await parser.parse()
        try:
            file = form.get("file")
            if not isinstance(file, UploadFile):
                raise HTTPException(400, "Select one contract file.")
            filename = file.filename or "upload"
            data = await file.read(limit + 1)
        finally:
            await form.close()
        if len(data) > limit:
            raise UploadTooLarge("Upload exceeds the configured limit.")
        if not data:
            raise HTTPException(400, "The file is empty.")
        await run_in_threadpool(validate_upload, data, max(limit, 32 * 1024 * 1024))
    except UploadTooLarge:
        raise HTTPException(413, "Upload exceeds the configured limit.") from None
    except (MultiPartException, ClientDisconnect, ValueError):
        raise HTTPException(400, "Malformed or incomplete upload.") from None
    except IngestError as exc:
        if exc.reason == "upload_too_large":
            raise HTTPException(413, "The expanded Word document exceeds the configured limit.") from None
        if exc.reason == "encrypted":
            raise HTTPException(422, "Remove document password protection and upload again.") from None
        raise HTTPException(415, "Use a readable TXT, DOCX, DOC or text PDF file.") from None
    except (zipfile.BadZipFile, NotImplementedError, RuntimeError):
        raise HTTPException(422, "The document archive could not be read.") from None
    if smoke_budget.enabled() and not free_smoke.enabled():
        try:
            smoke_budget.require_billing_bound()
        except smoke_budget.BudgetError as exc:
            raise HTTPException(503, str(exc)) from None
    processing = processing_info(response)
    if not processing["available"]:
        raise HTTPException(503, "Model configuration or credentials are unavailable.")
    external = tuple(provider["name"] for provider in processing["providers"] if provider["external"])
    if external and request.headers.get("X-Contract-Processing") != "external":
        raise HTTPException(409, "Confirm external processing before sending this contract.")
    try:
        rid = await run_in_threadpool(run.create, data, filename, external_providers=external)
    except smoke_budget.AlreadyClaimed as exc:
        raise HTTPException(409, str(exc)) from None
    except smoke_budget.BudgetError as exc:
        raise HTTPException(503, str(exc)) from None
    except OSError:
        raise HTTPException(503, "The upload could not be stored. Try again after checking storage.") from None
    background.add_task(run.analyze, rid)
    return {"id": rid, "status": "queued"}


@router.get("/{rid}")
def get_analysis(rid: str, response: Response) -> dict:
    try:
        record = run.load(rid)
    except run.UnknownRun:
        raise HTTPException(404, "No such analysis.", headers=NO_STORE) from None
    except (OSError, ValueError):
        raise HTTPException(503, "Stored analysis is temporarily unavailable.", headers=NO_STORE) from None
    response.headers.update(NO_STORE)
    return public_record(record)


@router.delete("/{rid}", status_code=204)
def delete_analysis(rid: str) -> Response:
    try:
        run._path(rid)                           # reject invalid IDs even though known deletions are idempotent
        run.delete(rid)
    except run.UnknownRun:
        raise HTTPException(404, "No such analysis.", headers=NO_STORE) from None
    except run.ActiveRun:
        raise HTTPException(409, "Wait for this analysis to finish before deleting it.", headers=NO_STORE) from None
    except (OSError, ValueError):
        raise HTTPException(503, "Deletion could not finish. Retry after checking storage.", headers=NO_STORE) from None
    return Response(status_code=204, headers=NO_STORE)


def public_record(record: dict) -> dict:
    """Recheck persisted evidence before serving it, including records from older releases."""
    legacy = record.get("citation_policy") != provenance.POLICY
    rows = record.get("bases", []) + record.get("items", [])
    by_chunk = {}
    if not legacy and any(row.get("basis") for row in rows):
        register = provenance.load_register()
        try:
            with closing(sqlite3.connect(basis.DEFAULT_DB.as_uri() + "?mode=ro", uri=True)) as con:
                for row in rows:
                    for entry in row.get("basis", []):
                        source = provenance.verified_source(con, register, chunk_id=entry["chunk_id"],
                                                           law=entry["law"], article=entry["dieu"],
                                                           ref=entry["ref"], text=entry["text"])
                        by_chunk[(entry["chunk_id"], entry["law"], entry["dieu"], entry["ref"], entry["text"])] = source
        except sqlite3.Error:
            by_chunk.clear()

    omitted = False
    for row in rows:
        kept = []
        for entry in row.get("basis", []):
            key = (entry["chunk_id"], entry["law"], entry["dieu"], entry["ref"], entry["text"])
            source = by_chunk.get(key)
            if source and source == entry.get("provenance"):
                kept.append({**entry, "provenance": source,
                             "label": basis.LegalBasis(entry["law"], entry["dieu"], entry["ref"], entry["text"],
                                                       "", entry["source"], entry["chunk_id"]).label})
        if legacy or len(kept) != len(row.get("basis", [])):
            omitted = True
            if "explanation" in row:
                row["explanation"] = None
            if row.get("basis"):
                issues = row.setdefault("grounding_issues", [])
                if "source_verification_excluded" not in issues:
                    issues.append("source_verification_excluded")
        row["basis"] = kept
        row.pop("candidates", None)
    if omitted:
        record["warnings"].append({
            "stage": "legal_basis", "message": "Đã ẩn căn cứ hoặc giải thích chưa xác minh. Hãy phân tích lại.",
        })
    for attempts in record.get("calls", {}).values():
        for attempt in attempts:
            kept = privacy.attempt_metadata(attempt)
            attempt.clear()
            attempt.update(kept)
    for model in record.get("versions", {}).get("models", {}).values():
        model.pop("base_url", None)
        if "error" in model:
            model["error"] = "Model profile unavailable."
    if not record.get("privacy_policy"):
        record["filename"] = record.get("filename", "").replace("\\", "/").rsplit("/", 1)[-1]
        if record.get("error"):
            record["error"]["message"] = "This analysis did not complete. Upload again to retry."
        for warnings in [record.get("warnings", [])] + [item.get("warnings", []) for item in rows]:
            for index, warning in enumerate(warnings):
                warnings[index] = ({"stage": warning.get("stage"), "message": "Legacy diagnostic omitted."}
                                   if isinstance(warning, dict) else "Legacy diagnostic omitted.")
    if record.get("status") == "done":
        items = record.get("items", [])
        missing_explanations = sum(not (item.get("explanation") or {}).get("summary") for item in items)
        missing_support = sum(not item.get("basis") for item in items)
        denied = sum(f"no explanation: {smoke_budget.ATTEMPT_DENIED}" in item.get("warnings", []) for item in items)
        detection_incomplete = record.get("detection_incomplete", False) or any(
            isinstance(warning, dict) and warning.get("stage") == "detect" and (
                warning.get("message", "").startswith("no findings from group ")
                or "finding(s) dropped after " in warning.get("message", "")
            ) for warning in record.get("warnings", [])
        )
        record["completion"] = {
            "partial": bool(missing_explanations or missing_support or detection_incomplete),
            "missing_explanations": missing_explanations,
            "missing_verified_support": missing_support,
            "explanation_admission_denied": denied,
            "detection_incomplete": detection_incomplete,
        }
    return record
