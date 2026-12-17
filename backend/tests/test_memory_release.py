import hashlib
import io
import json
import sqlite3
import urllib.error
from contextlib import closing
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from application.adapters import free_smoke, llm, smoke_budget
from application.analysis import run
from application.main import app
from application.modules.explain import packet_context
from application.modules.heuristic_memory import retriever
from application.modules.legal_basis import basis
from application.modules.legal_retrieval import kb


FIXTURE = Path(__file__).with_name("fixtures") / "memory-distant-rental.txt"
ANCHORS = (
    ("B-DEP-02", "Bên cho thuê có quyền giữ toàn bộ khoản tiền đặt cọc theo Điều 12 kể cả khi bên cho thuê vi phạm nghĩa vụ bàn giao nhà.", "Điều 12"),
    ("B-TRM-03", "Nếu bên thuê chấm dứt hợp đồng trước thời hạn mà không được bên cho thuê đồng ý, bên cho thuê được giữ toàn bộ khoản tiền đặt cọc quy định tại Điều 3.", "Điều 3"),
)
SETTINGS = {
    "MEMORY_RELEASE_PROFILE": "1",
    "EXPLANATION_CONTEXT_PACKET": "1",
    "EXPLANATION_SHORT_TERM_CONTEXT": "1",
    "EXPLANATION_SHORT_TERM_CONTRACT_BYTES": "4096",
    "EXPLANATION_CONTEXT_WINDOW": "18000",
    "RUN_TRACE_MODE": "metadata",
    "RUN_RETENTION_DAYS": "0",
    "DETECTION_MODE": "group",
    "OPENROUTER_API_KEY": "synthetic-only-transport-test",
}


@pytest.fixture
def release_settings(monkeypatch):
    for key, value in SETTINGS.items():
        monkeypatch.setenv(key, value)
    monkeypatch.setenv("PIPELINE_LLM_CONFIG", str(Path(run.BACKEND, "llm.openrouter.toml")))


def test_release_rejects_disabled_flags_and_invalid_budgets(release_settings, monkeypatch):
    packet_context.validate_release("metadata")
    for key, value in [
        ("EXPLANATION_CONTEXT_PACKET", "0"),
        ("EXPLANATION_SHORT_TERM_CONTEXT", "0"),
        ("EXPLANATION_CONTEXT_WINDOW", ""),
        ("EXPLANATION_CONTEXT_WINDOW", "6256"),
        ("EXPLANATION_SHORT_TERM_CONTRACT_BYTES", "12000"),
        ("EXPLANATION_SHORT_TERM_CONTRACT_BYTES", "-1"),
    ]:
        with monkeypatch.context() as scoped:
            scoped.setenv(key, value)
            with pytest.raises(RuntimeError, match="Memory release profile"):
                packet_context.validate_release("metadata")
    with pytest.raises(RuntimeError, match="metadata tracing"):
        packet_context.validate_release("full")


@pytest.fixture
def runtime(release_settings, monkeypatch, tmp_path):
    database = tmp_path / "baseline.db"
    kb.build(db_path=database)
    root = tmp_path / "runs"
    monkeypatch.setattr(run, "RUNS_DIR", root)
    monkeypatch.setattr(basis, "DEFAULT_DB", database)
    monkeypatch.setattr(basis, "warm", lambda: None)
    original_attach = basis.attach

    def attach_with_lexical(findings):
        with kb.LexicalRetriever(database) as lexical:
            return original_attach(findings, retriever=lexical, db_path=database)

    monkeypatch.setattr(basis, "attach", attach_with_lexical)

    def never_match_drafts(*args, **kwargs):
        pytest.fail("Draft guidance reached lexical trigger or exclusion matching")

    monkeypatch.setattr(retriever, "evidence", never_match_drafts)
    return root


@pytest.mark.parametrize("failure", [
    None, "provider", "adapter", "current_budget", "proposed_budget", "free_profile", "free_quota_exhausted",
])
def test_release_upload_to_actual_explanation_transport(runtime, monkeypatch, failure, record_property):
    sent = []
    requests = []
    budget_scenario = failure in {"current_budget", "proposed_budget"}
    free_scenario = failure in {"free_profile", "free_quota_exhausted"}
    if free_scenario:
        monkeypatch.setenv("RELEASE_SMOKE_MODE", "free")
        monkeypatch.setenv("PIPELINE_LLM_CONFIG", str(Path(run.BACKEND, "llm.openrouter.free.toml")))
        monkeypatch.setenv("OPENROUTER_FREE_SMOKE_API_KEY", "mock-free-profile")
        monkeypatch.setenv("FREE_SMOKE_REMAINING_TODAY", "11" if failure == "free_profile" else "10")
        monkeypatch.setenv("FREE_SMOKE_QUOTA_UTC_DATE", free_smoke.today())
        runtime.mkdir()
        smoke_budget.provision(runtime / free_smoke.LEDGER_NAME)
    if budget_scenario:
        monkeypatch.setenv("RELEASE_SMOKE_MODE", "1")
        monkeypatch.setattr(smoke_budget, "require_billing_bound", lambda: None)
        ledger = runtime / smoke_budget.LEDGER_NAME
        runtime.mkdir()
        smoke_budget.provision(ledger)
        if failure == "proposed_budget":
            # Evaluate the proposal in this test only. The live billing gate stays closed.
            monkeypatch.setattr(smoke_budget, "ATTEMPT_MICRODOLLARS", 10_000)
            monkeypatch.setattr(smoke_budget, "MAX_ATTEMPTS", 50)
    profile = llm.load_config()
    if failure == "adapter":
        original = llm.json_bytes

        def fail_to_encode_request(value):
            if isinstance(value, dict) and value.get("messages", [{}])[0].get("role") == "system":
                raise ValueError("synthetic serialization failure")
            return original(value)

        monkeypatch.setattr(llm, "json_bytes", fail_to_encode_request)
    if failure == "provider":
        profile["profiles"]["openrouter"]["retries"] = 0
        monkeypatch.setattr(llm, "load_config", lambda: profile)

    def transport(request, timeout):
        if request == free_smoke.CATALOG and free_scenario:
            return io.BytesIO(llm.json_bytes({"data": {"id": free_smoke.MODEL, "endpoints": [{
                "tag": "nvidia", "model_id": "nvidia/nemotron-3.5-super-vl:free", "status": 0,
                "pricing": {"prompt": "0", "completion": "0"}, "max_completion_tokens": 131072,
                "supported_parameters": ["max_tokens", "temperature", "reasoning", "response_format", "structured_outputs"],
            }]}}))
        assert request.full_url == "https://openrouter.ai/api/v1/chat/completions"
        body = json.loads(request.data)
        if free_scenario:
            assert body["model"] == "nvidia/nemotron-3.5-super-vl:free"
            assert body["provider"] == {
                "only": ["nvidia"], "allow_fallbacks": False, "require_parameters": True,
                "max_price": {"prompt": 0, "completion": 0, "request": 0},
            }
        if budget_scenario:
            assert body["model"] == smoke_budget.MODEL
            assert body["provider"]["only"] == ["deepinfra"]
            assert body["provider"]["allow_fallbacks"] is False
        if failure == "proposed_budget":
            assert len(request.data) <= 32 * 1024
        messages = body["messages"]
        prompt = messages[0]["content"]
        if messages[0]["role"] == "system":
            stage = "explain"
            assert llm.json_bytes(messages) in request.data
            assert len(llm.json_bytes(messages)) <= 11744
            payload = json.loads(messages[1]["content"])
            sent.append((payload, hashlib.sha256(llm.json_bytes(messages)).hexdigest(), len(llm.json_bytes(messages))))
            if failure == "provider":
                raise urllib.error.HTTPError(request.full_url, 503, "unavailable", {},
                                            io.BytesIO(b"sensitive synthetic provider error"))
            reply = {"summary": "Nội dung cần được làm rõ [L1].", "recommendation": "Hỏi thời điểm hoàn trả."}
        elif "DANH SÁCH RỦI RO:" in prompt:
            stage = "detect"
            reply = {"findings": [{"code": code, "kind": "present", "quote": quote,
                                   "issue": "Điều kiện giữ toàn bộ tiền cọc cần được làm rõ."}
                                  for code, quote, _ in ANCHORS if f"[{code}]" in prompt]}
        elif "CÁC ĐOẠN ỨNG VIÊN:" in prompt:
            stage = "legal_pick"
            reply = {"basis": ["C1"]}
        else:
            pytest.fail("Unexpected task or legacy dispatch for the valid strict release fixture")
        if free_scenario and stage == "detect":
            assert body["reasoning"] == {"enabled": False}
            assert body["response_format"]["json_schema"]["strict"] is True
        elif free_scenario:
            assert "response_format" not in body
        requests.append((stage, len(request.data), len(llm.json_bytes(messages)), body["max_tokens"]))
        return io.BytesIO(llm.json_bytes({"choices": [{"message": {"content": json.dumps(reply)},
                                                       "finish_reason": "stop"}]}))

    monkeypatch.setattr(llm._OPENER, "open", transport)
    with TestClient(app, base_url="http://127.0.0.1") as client:
        response = client.post("/analyses", files={"file": (FIXTURE.name, FIXTURE.read_bytes())},
                               headers={"X-Contract-Processing": "external"})
        assert response.status_code == 201, response.text
        rid = response.json()["id"]
        result = client.get(f"/analyses/{rid}").json()
        if free_scenario:
            expected_attempts = 11 if failure == "free_profile" else 10
            with closing(sqlite3.connect(runtime / free_smoke.LEDGER_NAME)) as db:
                assert db.execute("SELECT run_id, attempts, reserved FROM budget").fetchone() == (rid, expected_attempts, 0)
            assert len(requests) == expected_attempts
        if failure == "free_quota_exhausted":
            assert result["status"] == "done"
            assert len(result["items"]) == 2 and all(item["basis"] for item in result["items"])
            assert result["completion"] == {
                "partial": True, "missing_explanations": 1, "missing_verified_support": 0,
                "explanation_admission_denied": 1, "detection_incomplete": False,
            }
            traces = json.loads((runtime / f"{rid}.short-term-context.json").read_text(encoding="utf-8"))
            assert {entry["dispatch_outcome"] for entry in traces} == {"response", "adapter_rejected"}
            return
        if budget_scenario:
            with closing(sqlite3.connect(ledger)) as db:
                recorded = db.execute("SELECT run_id, attempts, reserved FROM budget").fetchone()
            assert recorded == (rid, len(requests), len(requests) * smoke_budget.ATTEMPT_MICRODOLLARS)
        if failure == "current_budget":
            assert result["status"] == "failed"
            assert all(stage == "detect" for stage, _, _, _ in requests)
            assert len(requests) == 5
            return
        if failure == "proposed_budget":
            grouped = {
                stage: [(body, messages, output) for task, body, messages, output in requests if task == stage]
                for stage in ("detect", "legal_pick", "explain")
            }
            assert len(grouped["detect"]) == 7
            assert len(grouped["legal_pick"]) == len(grouped["explain"]) == 2
            assert {stage: {row[2] for row in rows} for stage, rows in grouped.items()} == {
                "detect": {8000}, "legal_pick": {6000}, "explain": {6000},
            }
            record_property("stage_request_sizes", json.dumps(grouped))
        assert result["status"] == "done", result["error"]
        assert len(result["items"]) == 2
        assert all(item["basis"] for item in result["items"])
        assert all(bool(item["explanation"]) == (failure in {None, "proposed_budget", "free_profile"})
                   for item in result["items"])
        path = runtime / f"{rid}.short-term-context.json"
        metadata = path.read_text(encoding="utf-8")
        assert "synthetic-only-transport-test" not in metadata + json.dumps(result, ensure_ascii=False)
        assert "sensitive synthetic provider error" not in metadata + json.dumps(result, ensure_ascii=False)
        assert "10.000.000 đồng" not in metadata and '"packet":' not in metadata
        traces = json.loads(metadata)
        by_code = {entry["codes"][0]: entry for entry in traces}
        assert len(by_code) == 2
        if failure == "adapter":
            assert not sent
            assert all(not trace["packet_sent"] and trace["dispatch_outcome"] == "adapter_rejected" for trace in traces)
        else:
            assert len(sent) == 2
            text = result["document"]["text"]
            for packet, digest, length in sent:
                code = packet["risks"][0]["code"]
                trace = by_code[code]
                assert trace["packet_sent"] and trace["dispatch_attempted"]
                assert trace["dispatch_outcome"] == ("provider_error" if failure == "provider" else "response")
                assert (trace["message_sha256"], trace["full_prompt_bytes"], trace["prompt_allowance"]) == (digest, length, 11744)
                assert packet["run_id"] == rid
                assert packet["document_sha256"] == hashlib.sha256(text.encode()).hexdigest()
                assert packet["guidance"] == []
                for clause in packet["contract"]:
                    start, end = clause["start"], clause["end"]
                    assert clause["clause_id"] == f"clause-{start}-{end}"
                    assert clause["text"] == text[start:end]
                refs = [part for part in packet["contract"] if part["relation"] == "reference"]
                assert [part["label"] for part in refs] == [next(target for c, _, target in ANCHORS if c == code)]
                expected = (1054, 1399) if code == "B-DEP-02" else (219, 395)
                assert (refs[0]["start"], refs[0]["end"]) == expected
                assert refs[0]["clause_id"] in trace["packed_clause_ids"]
                if failure is None:
                    record_property(code, json.dumps({
                        "target_clause_id": refs[0]["clause_id"], "message_sha256": digest,
                        "full_prompt_bytes": length, "selected_text_bytes": trace["selected_text_bytes"],
                        "packet_sent": trace["packet_sent"], "dispatch_outcome": trace["dispatch_outcome"],
                    }))
                assert packet["legal_passages"][0]["citation_id"] == "L1"
                item = next(item for item in result["items"] if code in item["codes"])
                anchor = next(part for part in packet["contract"] if part["relation"] == "anchor")
                source = (274, 393) if code == "B-DEP-02" else (1102, 1252)
                assert (anchor["start"], anchor["end"]) == (item["char_start"], item["char_end"]) == source
                assert anchor["text"] == next(quote for c, quote, _ in ANCHORS if c == code)
                for legal in packet["legal_passages"]:
                    assert any(attachment["chunk_id"] == legal["chunk_id"]
                               and attachment["provenance"]["status"] == "text_verified"
                               and attachment["text"] == legal["text"] for attachment in item["basis"])
        assert client.delete(f"/analyses/{rid}").status_code == 204
        assert not path.exists()
