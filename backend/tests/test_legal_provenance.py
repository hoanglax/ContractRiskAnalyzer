from copy import deepcopy
from datetime import date
from contextlib import closing
import json
import sqlite3

import pytest

from application.modules.explain.explain import Item, check
from application.modules.legal_basis import provenance
from application.modules.legal_basis.basis import LegalBasis
from application.modules.legal_retrieval import kb


@pytest.fixture(scope="module")
def baseline(tmp_path_factory):
    db = tmp_path_factory.mktemp("release-kb") / "kb.db"
    kb.build(db_path=db)
    with closing(sqlite3.connect(db)) as con:
        yield con


def passage(con, chunk_id):
    law, article, ref, text = con.execute(
        "SELECT a.law, a.dieu_no, c.ref, c.text FROM chunks c "
        "JOIN articles a ON a.id = c.article_id WHERE c.id = ?", (chunk_id,),
    ).fetchone()
    return dict(chunk_id=chunk_id, law=law, article=article, ref=ref, text=text)


def test_every_release_citation_matches_current_baseline(baseline):
    register = provenance.load_register()
    assert len(register["passages"]) == 7
    for entry in register["passages"]:
        fields = passage(baseline, entry["chunk_id"])
        source = provenance.verified_source(baseline, register, **fields, on=date(2026, 12, 4))
        assert source["status"] == "text_verified"
        assert source["official_url"].startswith("https://")


@pytest.mark.parametrize("changed", [
    {"law": "nonexistent"}, {"article": 999}, {"ref": "99"},
    {"chunk_id": 999999}, {"text": "replaced text"},
])
def test_wrong_citation_identity_fails_closed(baseline, changed):
    fields = passage(baseline, 838) | changed
    assert provenance.verified_source(baseline, provenance.load_register(), **fields) is None


def test_retrievable_but_unreviewed_passages_are_ineligible(baseline):
    for chunk in (840, 1441, 1448):
        assert provenance.verified_source(baseline, provenance.load_register(), **passage(baseline, chunk)) is None


def test_manifest_cannot_replace_a_missing_sqlite_passage(baseline):
    fields = passage(baseline, 838)
    try:
        baseline.execute("DELETE FROM chunks WHERE id = 838")
        assert provenance.verified_source(baseline, provenance.load_register(), **fields) is None
    finally:
        baseline.rollback()


def test_rebuild_renumbers_passages_without_transferring_approval(tmp_path):
    corpus = tmp_path / "added"
    corpus.mkdir()
    # An identical copy under an unapproved law key shifts the row IDs and
    # must still be blocked even though its passage digest matches.
    (corpus / "aaa_audit_fixture.txt").write_bytes((kb.DEFAULT_CORPUS[0] / "luat_nha_o_2023.txt").read_bytes())
    db = tmp_path / "rebuilt.db"
    kb.build([corpus, kb.DEFAULT_CORPUS[0]], db)
    register = provenance.load_register()
    with closing(sqlite3.connect(db)) as con:
        for entry in register["passages"]:
            key = (entry["law"], entry["article"], entry["ref"])
            rebuilt_id, = con.execute(
                "SELECT c.id FROM chunks c JOIN articles a ON a.id = c.article_id "
                "WHERE a.law = ? AND a.dieu_no = ? AND c.ref = ?", key,
            ).fetchone()
            assert rebuilt_id != entry["chunk_id"]
            fields = passage(con, rebuilt_id)
            assert provenance.verified_source(con, register, **fields, on=date(2026, 12, 4))
            assert provenance.verified_source(con, register, **(fields | {"chunk_id": entry["chunk_id"]})) is None
        copied_id, = con.execute(
            "SELECT c.id FROM chunks c JOIN articles a ON a.id = c.article_id "
            "WHERE a.law = 'aaa_audit_fixture' AND a.dieu_no = 172 AND c.ref = '4'",
        ).fetchone()
        assert provenance.verified_source(con, register, **passage(con, copied_id)) is None
        # Even the right locator and index row cannot approve modified text.
        con.execute("UPDATE chunks SET text = text || ' changed' WHERE id = ?", (rebuilt_id,))
        assert provenance.verified_source(con, register, **passage(con, rebuilt_id)) is None


def test_duplicate_legal_locator_fails_closed(baseline):
    fields = passage(baseline, 3565)
    try:
        baseline.execute("INSERT INTO chunks (article_id, ref, text) "
                         "SELECT article_id, ref, text FROM chunks WHERE id = 3565")
        assert provenance.verified_source(baseline, provenance.load_register(), **fields) is None
    finally:
        baseline.rollback()


def test_source_absence_conflict_and_version_window(baseline, monkeypatch, tmp_path):
    fields = passage(baseline, 3565)
    register = provenance.load_register()
    inconsistent = deepcopy(register)
    entry = next(row for row in inconsistent["passages"] if row["chunk_id"] == fields["chunk_id"])
    inconsistent["passages"].append(dict(entry, sha256="0" * 64))
    assert provenance.verified_source(baseline, inconsistent, **fields) is None
    incomplete = deepcopy(register)
    del incomplete["sources"][fields["law"]]["official_url"]
    assert provenance.verified_source(baseline, incomplete, **fields) is None
    assert provenance.verified_source(baseline, register, **fields, on=date(2024, 7, 31)) is None
    assert provenance.verified_source(baseline, register, **fields, on=date(2027, 6, 30))
    assert provenance.verified_source(baseline, register, **fields, on=date(2027, 7, 1)) is None
    monkeypatch.setattr(provenance, "REGISTER", tmp_path / "missing.json")
    assert provenance.verified_source(baseline, provenance.load_register(), **fields) is None


@pytest.mark.parametrize("strict_packet", [True, False])
def test_release_explanation_accepts_only_scoped_reference_ids(strict_packet):
    item = Item("present", [], "HIGH", [], {}, basis=[
        LegalBasis("blds_2015", 328, "2", "Passage", "", "taxonomy", 838),
    ])

    def validate(summary):
        reply = json.dumps({"summary": summary, "recommendation": "Xem Điều 3 trong hợp đồng."})
        return check(reply, item, packet_citations=strict_packet, verified_citations=True)

    explanation, error = validate("Hãy kiểm tra điều kiện giữ cọc [L1].")
    assert not error
    assert explanation.cited == ["Bộ luật Dân sự 2015, Điều 328, khoản 2"]
    for summary in ("[L2]", "[L01]", "[C1]", "［L1］", "Theo Điều 999.", "Luật Nhà ở, Điều 328, khoản 2.",
                    "Điều 328 Bộ luật Dân sự.", "Theo 91/2015/QH13.", "Việc giữ cọc trái luật."):
        assert validate(summary)[0] is None, summary
