"""Export the December defense fixtures and measure their reproducible offline checks."""
import argparse
import csv
from hashlib import sha256
import json
import os
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from unittest.mock import patch

from application.modules.legal_retrieval import eval as retrieval, kb
from evaluate_context_selection import DATASET as SHORT_DATASET
from evaluate_heuristic_explanation import DATASET as EXPLANATION_DATASET, evaluate as replay_explanation

ROOT = Path(__file__).resolve().parents[2]
GOLDEN = ROOT / "data/heuristic_eval/golden_v1"
AI_LABELS = GOLDEN / "ai_prereview/golden_v1_ai_prereview_kb_checked.csv"
HUMAN_SHEET = GOLDEN / "human-review-sheet.csv"
DEMO = ROOT / "backend/tests/fixtures/memory-distant-rental.txt"
# Cover all seven existing scenario types and six risk families.
DETECTION_IDS = (1, 2, 3, 4, 5, 8, 9, 11, 13, 14, 16, 18, 19, 20, 21, 23, 25, 26, 29, 30, 31, 32, 33, 47)
EXPLANATION_IDS = (1, 2, 3, 4, 5, 7, 9, 11)
NOT_EVALUATED = "NOT EVALUATED"


def csv_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def sha256_lf(path):
    return sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def detection_pack():
    ai = {row["case_id"]: row for row in csv_rows(AI_LABELS)}
    human = {row["case_id"]: row for row in csv_rows(HUMAN_SHEET)}
    selected = []
    for number in DETECTION_IDS:
        case_id = f"GV1-{number:03}"
        row = ai[case_id]
        text = row["contract_text"]
        if text.replace("\r\n", "\n") != human[case_id]["scenario_text"].replace("\r\n", "\n"):
            raise ValueError(f"Contract text mismatch: {case_id}")
        selected.append({
            "case_id": case_id,
            "scenario_type": row["scenario_type"],
            "text": text,
            "label_status": "provisional_ai_heuristic_proxy",
            "candidate_taxonomy_codes": row["ai_taxonomy_codes"].split("; ") if row["ai_taxonomy_codes"] else [],
            "candidate_evidence_clause_ids": row["ai_evidence_clause_ids"].split("; ") if row["ai_evidence_clause_ids"] else [],
            "candidate_expected_heuristics": row["ai_expected_heuristic_ids"],
            "candidate_excluded_heuristics": row["ai_excluded_heuristic_ids"],
            "provisional_rationale": row["pre_review_reason"],
            "prior_human_decision": human[case_id]["reviewer_decision"] or None,
            "prediction_status": NOT_EVALUATED,
            "predicted_findings": None,
            "reviewed_findings": None,
            "reviewer": None,
            "review_notes": None,
        })
    return selected


def legal_pack(work):
    rows = [json.loads(line) for line in retrieval.EVAL.read_text(encoding="utf-8").splitlines()]
    rows = [row for row in rows if row["split"] == "test" and row["gold"]]
    db = work / "legal.db"
    counts = kb.build([ROOT / "data/legal_corpus"], db)
    with kb.LexicalRetriever(db) as retriever:
        scores, predictions = retrieval.evaluate(retriever, rows, 5, pool=50)
    with sqlite3.connect(db) as con:
        article_keys = set(con.execute("SELECT DISTINCT law, dieu_no FROM articles"))
    for row, (case_id, rank, top) in zip(rows, predictions, strict=True):
        assert row["id"] == case_id
        assert all((label["law"].removesuffix(".txt"), label["dieu"]) in article_keys for label in row["gold"])
        row["label_status"] = ("historical_human_authored_article_label" if row["gold_source"] == "hand"
                               else "historical_source_derived_article_label")
        row["lexical_rank"] = rank
        row["lexical_top_article"] = {"law": top.law, "article": top.dieu_no} if top else None
    return {"fixture_scores": scores, "articles": counts["articles"], "chunks": counts["chunks"], "queries": rows}


def explanation_pack(work):
    dataset = json.loads(EXPLANATION_DATASET.read_bytes())
    dataset["cases"] = [dataset["cases"][index - 1] for index in EXPLANATION_IDS]
    chosen = work / "explanation-fixtures.json"
    chosen.write_text(json.dumps(dataset, ensure_ascii=False), encoding="utf-8")
    with patch.dict(os.environ, {"EXPLANATION_CONTEXT_PACKET": "1", "EXPLANATION_SHORT_TERM_CONTEXT": "1",
                                 "MEMORY_RELEASE_PROFILE": "0"}):
        report = replay_explanation(chosen)
    return {
        "summary": report["summary"],
        "fixtures": [{**case, "label_status": "scripted_expected_output",
                      "replay": {arm: {key: result[arm][key] for key in ("outcome", "checks", "passed")}
                                 for arm in ("legacy", "enhanced")},
                      "prediction_status": NOT_EVALUATED, "predicted_explanation": None,
                      "reviewer": None, "review_notes": None}
                     for case, result in zip(dataset["cases"], report["cases"], strict=True)],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--short-replay", required=True, type=Path)
    args = parser.parse_args()
    short = json.loads(args.short_replay.read_bytes())
    short["fixtures"] = json.loads(SHORT_DATASET.read_bytes())["cases"]
    short["label_status"] = "scripted_expected_references"
    with TemporaryDirectory() as directory:
        work = Path(directory)
        report = {
            "pack_id": "cra-v1-defense-2026-12-22",
            "demo_fixture": DEMO.relative_to(ROOT).as_posix(),
            "inputs_sha256_lf": {path.relative_to(ROOT).as_posix(): sha256_lf(path) for path in (
                Path(__file__).resolve(), AI_LABELS, HUMAN_SHEET, DEMO, retrieval.EVAL,
                SHORT_DATASET, EXPLANATION_DATASET,
            )},
            "detection": detection_pack(),
            "legal_retrieval": legal_pack(work),
            "short_term_memory": short,
            "explanation": explanation_pack(work),
        }
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(f"Exported {len(report['detection'])} Detection cases, {len(report['legal_retrieval']['queries'])} legal queries, "
          f"{report['short_term_memory']['paired_summary']['1']['cases']} Short-term cases and "
          f"{len(report['explanation']['fixtures'])} Explanation cases.")


if __name__ == "__main__":
    main()
