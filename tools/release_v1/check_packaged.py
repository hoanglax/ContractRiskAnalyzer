"""Local HTTP checks against the explicitly isolated release-audit container."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

ROOT = Path("/app/audit-runs")
BASE = "http://127.0.0.1:8000"
FIXTURE = Path("/app/audit-fixtures/memory-distant-rental.txt").read_bytes()


def call(path, *, method=None, data=None, headers=None):
    request = urllib.request.Request(BASE + path, data=data, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(request, timeout=10) as answer:
            return answer.status, answer.read(), answer.headers
    except urllib.error.HTTPError as error:
        with error:
            return error.code, error.read(), error.headers


def upload(name, content, extra=None):
    data = (f'--audit-check\r\nContent-Disposition: form-data; name="file"; filename="{name}"\r\n\r\n'.encode()
            + content + b"\r\n--audit-check--\r\n")
    return call("/analyses", data=data, headers={
        "Content-Type": "multipart/form-data; boundary=audit-check",
        "X-Contract-Processing": "external",
        **(extra or {}),
    })


def submit(name, content):
    status, body, headers = upload(name, content)
    assert status == 201, (status, body)
    assert headers["Cache-Control"] == "no-store"
    return json.loads(body)["id"]


def fetch_run(rid):
    status, body, headers = call(f"/analyses/{rid}")
    assert status == 200 and headers["Cache-Control"] == "no-store"
    assert b"AUDIT_PRIVATE_PROVIDER_RESPONSE" not in body and b"synthetic-audit-credential" not in body
    return json.loads(body)


def wait_for(rid, condition, timeout=40):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        record = fetch_run(rid)
        if condition(record):
            return record
        time.sleep(0.15)
    raise AssertionError(f"Timed out waiting for analysis {rid}")


def terminal(rid):
    return wait_for(rid, lambda r: r["status"] in {"done", "failed"})


def formats():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        plain = root / "sample.txt"
        plain.write_bytes(FIXTURE)
        soffice = ["soffice", f"-env:UserInstallation={(root / 'profile').as_uri()}", "--headless"]
        subprocess.run(soffice + ["--infilter=Text (encoded):UTF8", "--convert-to", "docx",
                                  "--outdir", tmp, str(plain)], check=True, capture_output=True, timeout=30)
        docx = root / "sample.docx"
        for target in ("pdf", "doc:MS Word 97"):
            subprocess.run(soffice + ["--convert-to", target, "--outdir", tmp, str(docx)],
                           check=True, capture_output=True, timeout=30)
        for suffix in ("docx", "pdf", "doc"):
            source = root / f"sample.{suffix}"
            record = terminal(submit(source.name, source.read_bytes()))
            assert record["status"] == "done", (suffix, record["error"], record["warnings"])
            assert record["document"]["source"]["detected_type"] == suffix
            assert "đặt cọc" in record["document"]["text"].lower()
            print(f"Packaged {suffix.upper()} ingestion and analysis passed")


def verify():
    assert call("/")[0] == call("/ready")[0] == 200
    assert call("/ready", headers={"Host": "untrusted.example"})[0] == 400
    assert upload("contract.txt", FIXTURE, {"Origin": "https://untrusted.example"})[0] == 403
    assert upload("contract.txt", FIXTURE, {"X-Contract-Processing": ""})[0] == 409
    assert upload("contract.txt", b"x" * (10 * 1024 * 1024 + 1))[0] == 413
    assert upload("contract.png", b"\x89PNG\r\n\x1a\n")[0] == 415
    privacy = json.loads(call("/privacy")[1])
    assert privacy["trace_mode"] == "metadata" and privacy["retention_days"] == 0
    assert privacy["providers"] == [{"name": "OpenRouter", "external": True}]
    rid = submit("fixture.txt", FIXTURE)
    record = terminal(rid)
    assert record["status"] == "done" and len(record["items"]) == 2
    assert [clause["label"] for clause in record["document"]["structure"]["clauses"]] == [
        f"Điều {number}" for number in range(1, 13)
    ]
    assert all(item["basis"] and item["explanation"] for item in record["items"]), record["warnings"]
    assert all(passage["provenance"]["status"] == "text_verified" and passage["provenance"]["official_url"]
               for item in record["items"] for passage in item["basis"])
    assert {passage["chunk_id"] for item in record["items"] for passage in item["basis"]} == {838, 1069}
    assert all(record["document"]["text"][item["char_start"]:item["char_end"]] == item["quote"]
               for item in record["items"])
    assert any(a.get("response_issue") == "output_limit" for a in record["calls"]["detect"])
    assert any(a.get("repair") for a in record["calls"]["detect"])
    traces = json.loads((ROOT / f"{rid}.short-term-context.json").read_text(encoding="utf-8"))
    assert len(traces) == 2
    expected_references = {"B-DEP-02": "clause-1054-1399", "B-TRM-03": "clause-219-395"}
    for trace in traces:
        assert trace["packet_sent"] and trace["dispatch_outcome"] == "response"
        assert trace["full_prompt_bytes"] <= 11744
        assert expected_references[trace["codes"][0]] in trace["packed_clause_ids"]
        assert "packet" not in trace
    assert all(attempt["context_packet"]["guidance"] == [] for attempt in record["calls"]["explain"])
    (ROOT / ".audit-completed-id").write_text(rid, encoding="ascii")
    sizes = [trace["full_prompt_bytes"] for trace in traces]
    print(f"Packaged TXT run {rid}: two verified results, length repair and bidirectional metadata dispatch ({sizes} bytes)")

    flag = ROOT / ".audit-reject-explanation"
    flag.touch(exist_ok=False)
    try:
        result = terminal(submit("partial.txt", FIXTURE))
        assert result["status"] == "done" and len(result["items"]) == 2
        assert result["completion"]["partial"] and result["completion"]["missing_explanations"] == 2
        assert all(item["basis"] and not item["explanation"] for item in result["items"])
        assert any("[L99]" in w["message"] for w in result["warnings"])
        print("Packaged citation rejection preserved partial results")
    finally:
        flag.unlink()
    flag = ROOT / ".audit-withhold-basis"
    flag.touch(exist_ok=False)
    try:
        result = terminal(submit("missing-support.txt", FIXTURE))
        assert result["status"] == "done" and len(result["items"]) == 2
        assert result["completion"]["partial"] and result["completion"]["missing_verified_support"] == 1
        assert sum(bool(item["basis"]) for item in result["items"]) == 1
        unsupported = next(item for item in result["items"] if not item["basis"])
        assert unsupported["explanation"]["summary"] == "Cần làm rõ khoản tiền giữ lại."
        print("Packaged partial result counted one finding without verified legal support")
    finally:
        flag.unlink()
    failed = terminal(submit("detection-failure.txt", FIXTURE + b"\nAUDIT_FAIL_DETECTION"))
    assert failed["status"] == "failed" and failed["error"]["code"] == "detection_failed"
    print("Packaged unusable Detection returned a terminal actionable failure")
    formats()


def hold():
    rid = submit("interrupted.txt", FIXTURE + b"\nAUDIT_HOLD_DETECTION")
    wait_for(rid, lambda row: row["status"] == "running" and row["stage"] == "detect")
    assert call(f"/analyses/{rid}", method="DELETE")[0] == 409
    (ROOT / ".audit-held-id").write_text(rid, encoding="ascii")
    print(f"Active analysis {rid} rejected deletion")


def recovered():
    rid = (ROOT / ".audit-held-id").read_text(encoding="ascii")
    row = fetch_run(rid)
    assert row["status"] == "failed" and row["error"]["code"] == "interrupted" and not row["calls"]
    done = (ROOT / ".audit-completed-id").read_text(encoding="ascii")
    assert fetch_run(done)["status"] == "done"
    assert (ROOT / f"{done}.short-term-context.json").is_file()
    assert call(f"/analyses/{rid}", method="DELETE")[0] == 204
    assert call(f"/analyses/{rid}")[0] == 404
    assert not list(ROOT.glob(f"{rid}.*"))
    assert (ROOT / f"{done}.upload").is_file()
    print("Restart retained the completed run and interrupted the active run without replay; deletion was scoped")


if os.environ.get("RELEASE_AUDIT_MODE") != "1" or os.environ.get("RUNS_DIR") != str(ROOT):
    raise SystemExit("Packaged checks require the isolated audit container.")
{"verify": verify, "hold": hold, "recovered": recovered}[sys.argv[1]]()
