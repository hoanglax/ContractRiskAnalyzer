"""Build the authorized legal candidate and a separate lexical expansion diagnostic."""
import argparse
from contextlib import closing
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
import subprocess

from application.modules.legal_basis import provenance
from application.modules.legal_retrieval import eval as benchmark, kb
from application.modules.legal_retrieval.dense import kb_fingerprint

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "data/legal_corpus"
VECTOR_MANIFEST = ROOT / "data/legal_vectors/vec_80m.json"
EXPANSION_REVISION = "bc840198817d50169d42bc9d554ac8c31acc770d"
VERSION = "v1.0-legal-promotion-rc1"


def digest(data):
    return sha256(data).hexdigest()


def copy_diagnostic_inputs(worktree, destination):
    evidence = worktree / "data/evaluation_audit/legal_expansion"
    audit = json.loads((evidence / "results.json").read_bytes())
    if audit["source"] != EXPANSION_REVISION:
        raise ValueError("Unexpected expansion source revision")
    candidates = []
    for row in audit["file_audit"]:
        original = (evidence / "originals" / row["original"]).read_bytes()
        blob = subprocess.check_output(["git", "cat-file", "blob", row["git_blob"]], cwd=ROOT)
        if original != blob or digest(original) != row["origin_sha256"]:
            raise ValueError(f"Expansion original changed: {row['original']}")
        normalized = row["imported"]
        if normalized:
            source = worktree / "data/legal_corpus" / normalized
            text = source.read_bytes().replace(b"\r\n", b"\n")
            if digest(text) != row["normalization"]["sha256"]:
                raise ValueError(f"Staged expansion text changed: {normalized}")
            (destination / normalized).write_bytes(text)
        candidates.append({
            "document_number": row["instrument_number_in_header"],
            "original": row["original"],
            "origin_sha256": row["origin_sha256"],
            "diagnostic_file": normalized,
            "diagnostic_sha256": row["normalization"]["sha256"] if normalized else None,
            "promotion_status": "blocked",
        })
    if len(candidates) != 16 or sum(bool(row["diagnostic_file"]) for row in candidates) != 15:
        raise ValueError("Expected the 15 staged imports and one excluded instrument")
    return candidates


def evaluate(corpus, db, register, on):
    counts = kb.build(corpus, db)
    if kb.verify(db, corpus):
        raise ValueError(f"Source-slice verification failed: {db}")
    sources = []
    with closing(sqlite3.connect(db)) as con:
        integrity = con.execute("PRAGMA integrity_check").fetchall()
        fts_rows, = con.execute("SELECT COUNT(*) FROM chunks_fts").fetchone()
        if integrity != [("ok",)] or fts_rows != counts["chunks"]:
            raise ValueError(f"SQLite or FTS5 integrity failed: {db}")
        ambiguous = con.execute(
            "SELECT law, dieu_no FROM articles GROUP BY law, dieu_no "
            "HAVING dieu_no IS NULL OR COUNT(*) <> 1 LIMIT 1"
        ).fetchone()
        if ambiguous:
            raise ValueError(f"Unusable stable article locator: {ambiguous}")
        fingerprint = kb_fingerprint(con)
        for entry in register["passages"]:
            law, article, ref = (entry[key] for key in ("law", "article", "ref"))
            rows = con.execute(
                "SELECT a.id, a.text, c.id, c.text FROM chunks c JOIN articles a ON c.article_id = a.id "
                "WHERE a.law = ? AND a.dieu_no = ? AND c.ref = ?", (law, article, ref),
            ).fetchall()
            if len(rows) != 1:
                raise ValueError(f"Missing or ambiguous reviewed passage: {law}/{article}/{ref}")
            article_id, article_text, chunk_id, text = rows[0]
            source = provenance.verified_source(
                con, register, chunk_id=chunk_id, law=law, article=article, ref=ref, text=text, on=on,
            )
            if not source:
                raise ValueError(f"Citation verification failed: {law}/{article}/{ref}")
            sources.append({
                "article_key": [source["document_number"], article],
                "passage_key": [law, article, ref, entry["sha256"]],
                "article_sha256": digest(article_text.encode("utf-8")),
                "source": source,
                "approved_snapshot_chunk_id": entry["chunk_id"],
                "article_row_id": article_id,
                "chunk_row_id": chunk_id,
            })
    dataset = [json.loads(line) for line in benchmark.EVAL.read_bytes().splitlines()]
    with kb.LexicalRetriever(db) as retriever:
        scores, detail = benchmark.evaluate(retriever, [row for row in dataset if row["split"] == "test"], 5)
    return {
        **counts,
        "indexed_files": len(counts["per_law"]),
        "distinct_instruments": len(counts["per_law"]) - 1,  # Decree 96 includes the model appendix.
        "fts_rows": fts_rows,
        "chunk_fingerprint": fingerprint,
        "stable_article_locator": ["law", "dieu_no"],
        "lexical_scores": scores,
        "article_ranks": {case: rank for case, rank, _ in detail},
        "verified_passages": sources,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path, help="New directory for candidate files")
    parser.add_argument("--expansion-worktree", type=Path, default=ROOT / ".cache/legal-kb-expansion-worktree")
    parser.add_argument("--review-date", type=date.fromisoformat, required=True)
    args = parser.parse_args()
    if kb.TOKENIZER != "pairs":
        parser.error("Use KB_TOKENIZER=pairs for the frozen comparison")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    staged = output / "diagnostic-corpus"
    staged.mkdir()
    candidates = copy_diagnostic_inputs(args.expansion_worktree.resolve(), staged)
    register = provenance.load_register()
    if len(register["passages"]) != 7:
        raise ValueError("The freeze requires all seven original approvals")

    # No expansion source has independent approval. Only the baseline is
    # admitted to the release candidate. The larger DB is for offline scoring.
    baseline = evaluate([BASE], output / "legal_kb.db", register, args.review_date)
    expected_fingerprint = json.loads(VECTOR_MANIFEST.read_bytes())["kb_sha"]
    if baseline["chunk_fingerprint"] != expected_fingerprint:
        raise ValueError("The admitted corpus differs from the frozen baseline")
    for source in BASE.glob("*.txt"):
        with (staged / source.name).open("xb") as target:
            target.write(source.read_bytes())
    expanded = evaluate([staged], output / "diagnostic-expanded.db", register, args.review_date)
    for original, rebuilt in zip(baseline["verified_passages"], expanded["verified_passages"], strict=True):
        if any(original[key] != rebuilt[key] for key in ("passage_key", "article_sha256", "source")):
            raise ValueError(f"Reviewed source changed during rebuild: {original['article_key']}")
    manifest = {
        "version": VERSION,
        "review_date": args.review_date.isoformat(),
        "expansion_source": EXPANSION_REVISION,
        "source_register_sha256": digest(provenance.REGISTER.read_bytes()),
        "newly_eligible_instruments": 0,
        "admitted_candidate": baseline,
        "lexical_diagnostic_only": expanded,
        "expansion_instruments": candidates,
    }
    (output / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
                                           encoding="utf-8")
    print(output / "manifest.json")


if __name__ == "__main__":
    main()
