"""Replay local legal inventory and the paired synthetic Explanation experiment."""

import argparse
from collections import Counter
from contextlib import closing
from hashlib import sha256
import json
import os
from pathlib import Path
import sqlite3
import subprocess
from tempfile import TemporaryDirectory
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LEGAL = "data/legal_corpus"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def legal():
    import numpy as np
    from application.modules.legal_retrieval import eval as benchmark, kb
    from application.modules.legal_retrieval.dense import check_kb, kb_fingerprint

    if kb.TOKENIZER != "pairs":
        raise ValueError("Set KB_TOKENIZER=pairs")
    rows = [json.loads(line) for line in benchmark.EVAL.read_text(encoding="utf-8").splitlines()]
    test = [row for row in rows if row["split"] == "test"]
    metadata = json.loads((ROOT / "data/legal_vectors/vec_80m.json").read_text())
    vectors = np.load(ROOT / "data/legal_vectors/vec_80m.npy", mmap_mode="r")
    snapshots = {}
    for ref in ("a0ad1f5", "136c4c5", "a50e442", "bc84019"):
        manifest = git("ls-tree", "-rz", ref, "--", LEGAL).decode().strip("\0").split("\0")
        blobs = {}
        extensionless = []
        for entry in manifest:
            info, name = entry.split("\t")
            path = Path(name)
            if path.suffix == ".txt":
                blobs[path.name] = info.split()[2]
            elif not path.suffix:
                extensionless.append(path.name)
        with TemporaryDirectory(dir=HERE) as directory:
            work = Path(directory)
            for name, blob in blobs.items():
                (work / name).write_bytes(git("cat-file", "blob", blob))
            db = work / "audit.db"
            result = {"commit": git("rev-parse", ref).decode().strip(), "txt_blobs": blobs,
                      "extensionless_files": extensionless}
            snapshots[ref] = result
            try:
                counts = kb.build([work], db)
            except ValueError as error:
                result["build_error"] = str(error)
                continue
            del counts["db"]
            result.update(counts)
            with closing(sqlite3.connect(db)) as conn:
                result["fts_rows"] = conn.execute("SELECT count(*) FROM chunks_fts").fetchone()[0]
                result["chunk_fingerprint"] = kb_fingerprint(conn)
                try:
                    check_kb("80m", metadata, conn, vectors.shape[0])
                    result["matches_current_vector_manifest"] = True
                except RuntimeError:
                    result["matches_current_vector_manifest"] = False
                article_keys = set(conn.execute("SELECT DISTINCT law, dieu_no FROM articles"))
                result["missing_test_gold"] = sorted({
                    (label["law"].removesuffix(".txt"), label["dieu"])
                    for row in test for label in row["gold"]
                } - article_keys)
            if ref in ("a0ad1f5", "136c4c5"):
                with kb.LexicalRetriever(db) as retriever:
                    stats, details = benchmark.evaluate(retriever, test, 5, pool=50)
                result["test_stats"] = stats
                result["test_ranks"] = {qid: rank for qid, rank, _ in details}
    return {
        "tokenizer": kb.TOKENIZER, "vectors_shape": vectors.shape, "vectors_metadata": metadata,
        "dataset_count": len(rows), "test_count": len(test),
        "label_strata": dict(Counter(
            "/".join((row["split"], row["tier"], row.get("gold_source") or "none"))
            for row in rows
        )), "snapshots": snapshots,
    }


def short():
    from evaluate_context_selection import DATASET, evaluate
    from evaluate_heuristic_explanation import PROFILE
    from application.modules.detection.finding import Finding, ground
    from application.modules.detection.lens import from_taxonomy
    from application.modules.explain import explain as ex, packet_context as pc
    from application.modules.ingestion.ingest import Clause, Document, Structure
    from application.modules.short_term_memory import RunClauseIndex, RunScope
    from application.modules.taxonomy import taxonomy

    dataset = json.loads(DATASET.read_text(encoding="utf-8"))
    window = 10000
    allowance = window - PROFILE["profiles"]["offline_fixture"]["sampling"]["max_tokens"] - pc.SAFETY_MARGIN
    tax = taxonomy.load()
    rows = []
    for case in dataset["cases"]:
        spans = []
        start = 0
        for section in case["sections"]:
            heading = section.splitlines()[0]
            end = start + len(section)
            spans.append(Clause(heading, heading, start, end))
            start = end + 1
        doc = Document("\n".join(case["sections"]), {}, structure=Structure(clauses=spans))
        scope = RunScope.for_document(case["id"], doc)
        with RunClauseIndex(scope, doc) as index:
            primary = index.by_id(scope, case["primary_clause_id"])
        quote = primary.text
        findings, rejected = ground([Finding("present", "Synthetic risk", "B-DEP-04", quote)],
                                    doc, from_taxonomy(tax))
        assert len(findings) == 1 and not rejected
        for flag in ("0", "1"):
            calls, traces = [], []

            def chat(task, messages, **options):
                assert task == "explain" and not calls
                calls.append(messages)
                return ex.llm.LLMResult('{"summary":"Fixture","recommendation":"Fixture"}',
                                        "stop", {}, "offline", "offline")

            with (patch.dict(os.environ, {pc.FLAG: "1", pc.SHORT_TERM_FLAG: flag, pc.WINDOW: str(window),
                                         pc.CONTRACT_BUDGET: str(case["budget_bytes"])}),
                  patch.object(ex.llm, "chat", chat),
                  patch.object(ex.llm, "load_config", return_value=PROFILE),
                  patch.object(ex.llm.urllib.request, "urlopen",
                               side_effect=AssertionError("HTTP disabled")) as http):
                out = ex.explain(doc, findings, [{"code": "B-DEP-04", "basis": []}], tax=tax,
                                 context_run_id=case["id"], context_traces=traces)
                http.assert_not_called()
            assert len(calls) == 1
            trace = traces[0] if traces else {}
            attempt = out["attempts"][0].get("context_packet") or {}
            if attempt.get("mode") == "enhanced":
                parts = json.loads(calls[0][1]["content"])["contract"]
                assert all(part["text"] == doc.text[part["start"]:part["end"]] for part in parts)
                shipped = [part["clause_id"] for part in parts if part["relation"] != "anchor"]
                references = [part["clause_id"] for part in parts if part["relation"] == "reference"]
                contract_bytes = sum(len(part["text"].encode("utf-8")) for part in parts)
            else:
                assert len(calls[0]) == 1 and quote in calls[0][0]["content"]
                shipped = []
                references = []
                contract_bytes = len(quote.encode("utf-8"))
            expected = set(case["expected_relevant_ids"])
            hits = len(expected.intersection(references[:dataset["k"]]))
            rows.append({
                "id": case["id"], "flag": flag, "expected_secondary": sorted(expected),
                "sent_secondary": shipped, "sent_references": references, "hit_at_k": hits,
                "recall_at_k": hits / len(expected) if expected else None,
                "secondary_tp": len(expected.intersection(shipped)),
                "secondary_unlabeled": sorted(set(shipped) - expected),
                "prompt_bytes": pc.message_size(calls[0]), "prompt_allowance": allowance,
                "contract_bytes": contract_bytes, "contract_budget": case["budget_bytes"],
                "packet_status": attempt.get("packet_status"), "dispatch": attempt.get("mode", "legacy"),
                "short_term_trace": trace,
            })
    summary = {}
    for flag in ("0", "1"):
        arm = [row for row in rows if row["flag"] == flag]
        recalls = [row["recall_at_k"] for row in arm if row["recall_at_k"] is not None]
        summary[flag] = {
            "cases": len(arm), "recall_cases": len(recalls),
            "macro_reference_recall_at_k": sum(recalls) / len(recalls),
            "expected_reference_targets": sum(len(row["expected_secondary"]) for row in arm),
            "expected_reference_hits_at_k": sum(row["hit_at_k"] for row in arm),
            "secondary_spans_sent": sum(len(row["sent_secondary"]) for row in arm),
            "unlabeled_secondary_spans_sent": sum(len(row["secondary_unlabeled"]) for row in arm),
            "ready_packet_cases": sum(row["packet_status"] == "ready" for row in arm),
            "dispatch_counts": dict(Counter(row["dispatch"] for row in arm)),
            "prompt_budget_compliant_cases": sum(row["prompt_bytes"] <= allowance for row in arm),
            "total_prompt_bytes": sum(row["prompt_bytes"] for row in arm),
            "total_contract_bytes": sum(row["contract_bytes"] for row in arm),
        }
    return {"commit": git("rev-parse", "HEAD").decode().strip(), "dataset": DATASET.name,
            "dataset_sha256": sha256(DATASET.read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
            "k": dataset["k"], "p2_replay": evaluate(dataset), "paired_summary": summary, "paired": rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("measurement", choices=("legal", "short"))
    parser.add_argument("--output", type=Path, help="Write to a new file instead of the historical report")
    args = parser.parse_args()
    report = {"legal": legal, "short": short}[args.measurement]()
    target = args.output or HERE / f"{args.measurement}-results.json"
    with target.open("x" if args.output else "w", encoding="utf-8") as artifact:
        json.dump(report, artifact, ensure_ascii=False, indent=2)
        artifact.write("\n")
