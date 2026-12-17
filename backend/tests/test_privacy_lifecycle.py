import io
import logging
import urllib.error
from pathlib import Path
from unittest import mock

import pytest
from fastapi.testclient import TestClient

from application.adapters import llm
from application.analysis import privacy, run
from application.main import app
from application.modules.ingestion.ingest import RUN_SCRATCH

LOCAL = llm.DEFAULT
REMOTE = {"default_profile": "external", "profiles": {"external": {
    "base_url": "https://openrouter.ai/api/v1", "allow_remote": True, "api_key_env": "TEST_RUN_KEY",
}}}
SAMPLE = b"Short synthetic rental fixture."


@pytest.fixture
def storage(tmp_path, monkeypatch):
    root = tmp_path / "runs"
    monkeypatch.setattr(run, "RUNS_DIR", root)
    monkeypatch.setattr(run, "versions", lambda: {})
    monkeypatch.setattr(llm, "load_config", lambda: LOCAL)
    monkeypatch.setattr("application.main.basis.warm", lambda: None)
    monkeypatch.setenv("RUN_RETENTION_DAYS", "0")
    monkeypatch.setenv("RUN_TRACE_MODE", "metadata")
    return root


@pytest.fixture
def client(storage):
    return TestClient(app, base_url="http://127.0.0.1")


def upload(client, data=SAMPLE, filename="sample.txt", **kwargs):
    return client.post("/analyses", files={"file": (filename, data)}, **kwargs)


def test_upload_normalizes_display_name_and_retains_failed_run(client, storage):
    response = upload(client, filename=r"..\..\outside.txt")
    assert response.status_code == 201
    assert response.headers["cache-control"] == "no-store"
    rid = response.json()["id"]
    record = client.get(f"/analyses/{rid}").json()
    assert record["filename"] == "outside.txt"
    assert record["status"] == "failed"
    assert record["error"]["code"] == "no_text"
    assert sorted(p.name for p in storage.iterdir()) == [f"{rid}.json", f"{rid}.upload"]


def test_rejects_bad_type_empty_and_malformed_request(client, storage):
    assert upload(client, b"").status_code == 400
    assert upload(client, b"PK\x03\x04 damaged").status_code in {415, 422}
    assert upload(client, b"\x89PNG\r\n\x1a\n", "renamed.pdf").status_code == 415
    assert client.post("/analyses", content="bad", headers={"Content-Type": "multipart/form-data"}).status_code == 400
    assert client.post("/analyses", files={"other": ("name.txt", SAMPLE)}).status_code == 400
    assert not storage.exists()


def test_limits_file_body_and_expanded_word_archive(client, storage, monkeypatch):
    import zipfile

    monkeypatch.setenv("UPLOAD_MAX_BYTES", "65536")
    assert upload(client, b"x" * 65537).status_code == 413
    assert client.post("/analyses", headers={
        "Content-Type": "multipart/form-data; boundary=x", "Content-Length": "999999999",
    }).status_code == 413
    body = iter([b'--x\r\nContent-Disposition: form-data; name="file"; filename="x.txt"\r\n\r\n', b"x" * 140000])
    response = client.post("/analyses", content=body, headers={"Content-Type": "multipart/form-data; boundary=x"})
    assert response.status_code == 413
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("word/document.xml", b"x" * (32 * 1024 * 1024 + 1))
    assert upload(client, data.getvalue(), "compressed.docx").status_code == 413
    assert not storage.exists()


def test_rollback_and_atomic_failure_leave_no_staging_files(storage, monkeypatch):
    replace = Path.replace

    def locked_source(path, target):
        if target.suffix == ".upload":
            raise PermissionError("synthetic Windows sharing violation")
        return replace(path, target)

    monkeypatch.setattr(Path, "replace", locked_source)
    with pytest.raises(PermissionError):
        run.create(SAMPLE, "fixture")
    assert list(storage.iterdir()) == []


def test_error_and_recovery_clean_scoped_conversion_files(client, storage, monkeypatch):
    def converter(*args):
        scratch = RUN_SCRATCH.get()
        scratch.mkdir()
        (scratch / "profile").write_text("synthetic conversion data", encoding="utf-8")
        raise RuntimeError("secret sample body or internal path")

    monkeypatch.setattr(run, "ingest", converter)
    rid = upload(client).json()["id"]
    r = client.get(f"/analyses/{rid}")
    assert r.json()["error"]["code"] == "internal"
    assert "secret sample" not in r.text
    assert not (storage / f"{rid}.scratch").exists()


@pytest.mark.parametrize("state", ["queued", "running"])
def test_active_delete_conflicts_and_restart_marks_interrupted(client, storage, state, monkeypatch):
    rid = run.create(SAMPLE, "synthetic.txt")
    record = run.load(rid)
    record["status"] = state
    run._save(record)
    (storage / f"{rid}.short-term-context.json.tmp").write_text("synthetic converter remainder")
    assert client.delete(f"/analyses/{rid}").status_code == 409
    analyze = mock.Mock(side_effect=AssertionError("never replay interrupted upload"))
    monkeypatch.setattr(run, "analyze", analyze)
    with TestClient(app, base_url="http://127.0.0.1") as restarted:
        result = restarted.get(f"/analyses/{rid}").json()
        assert result["status"] == "failed" and result["error"]["code"] == "interrupted"
        assert not (storage / f"{rid}.short-term-context.json.tmp").exists()
        assert (storage / f"{rid}.upload").exists()
        assert restarted.delete(f"/analyses/{rid}").status_code == 204
        assert restarted.get(f"/analyses/{rid}").status_code == 404
    analyze.assert_not_called()


def test_delete_retries_and_never_touches_other_records(client, storage, monkeypatch):
    rid = upload(client).json()["id"]
    other = run.create(SAMPLE, "other.txt")
    for suffix in (".json.tmp", ".short-term-context.json", ".short-term-context.tmp"):
        (storage / f"{rid}{suffix}").write_text("synthetic artifact")
    shared = storage / "legal_kb.db"
    shared.write_bytes(b"keep")
    link = storage / f"{rid}.upload.tmp"
    try:
        link.symlink_to(shared)
    except OSError:                              # Windows without symlink privileges
        link.write_bytes(b"synthetic remainder")
    unlink = Path.unlink
    with monkeypatch.context() as failed:
        failed.setattr(Path, "unlink", lambda path, *a, **kw: (
            (_ for _ in ()).throw(PermissionError("locked"))
            if path.name == f"{rid}.short-term-context.json" else unlink(path, *a, **kw)
        ))
        assert client.delete(f"/analyses/{rid}").status_code == 503
        assert (storage / f"{rid}.json").exists()
    assert client.delete(f"/analyses/{rid}").status_code == 204
    assert client.delete(f"/analyses/{rid}").status_code == 204
    assert client.delete("/analyses/%2e%2e%2flegal_kb.db").status_code == 404
    assert not list(storage.glob(f"{rid}.*"))
    assert shared.read_bytes() == b"keep"
    assert run.load(other)["status"] == "queued"


def test_opt_in_expiration_and_completed_record_reopen(client, storage):
    terminal = {}
    for state in ("done", "failed"):
        rid = run.create(SAMPLE, "synthetic.txt")
        rec = run.load(rid)
        rec.update(status=state, finished_at="2020-01-01T00:00:00+00:00")
        run._save(rec)
        terminal[state] = rid
    run.expire(0)
    assert privacy.retention_days() == 0
    with TestClient(app, base_url="http://127.0.0.1") as restarted:
        for state, rid in terminal.items():
            assert restarted.get(f"/analyses/{rid}").json()["status"] == state
        active = run.create(SAMPLE, "active.txt")
        run.expire(1)
        assert all(restarted.get(f"/analyses/{rid}").status_code == 404 for rid in terminal.values())
        assert run.load(active)["status"] == "queued"


def test_worker_storage_cannot_be_shared(storage):
    with run.storage_owner():
        with pytest.raises(RuntimeError, match="already in use"):
            with run.storage_owner():
                pytest.fail("second worker acquired the same storage")
    with run.storage_owner():
        pass


def test_origin_and_host_allow_only_private_ui(client, storage):
    assert upload(client, headers={"Origin": "https://example.invalid"}).status_code == 403
    assert client.get("/privacy", headers={"Host": "example.invalid"}).status_code == 400
    assert not storage.exists()


def test_external_disclosure_and_missing_credentials_are_network_free(client, storage, monkeypatch):
    monkeypatch.setattr(llm, "load_config", lambda: REMOTE)
    monkeypatch.delenv("TEST_RUN_KEY", raising=False)
    info = client.get("/privacy").json()
    assert info["providers"] == [{"name": "OpenRouter", "external": True}]
    assert not info["available"]
    assert upload(client).status_code == 503
    assert not storage.exists()
    monkeypatch.setenv("TEST_RUN_KEY", "synthetic-secret-key")
    assert "synthetic-secret-key" not in client.get("/privacy").text
    assert upload(client).status_code == 409
    response = upload(client, headers={"X-Contract-Processing": "external"})
    assert response.status_code == 201
    assert run.load(response.json()["id"])["external_providers"] == ["OpenRouter"]


def test_provider_error_body_and_exception_are_not_logged_or_returned(client, storage, monkeypatch):
    logs = io.StringIO()
    handler = logging.StreamHandler(logs)
    logger = logging.getLogger("application")
    logger.addHandler(handler)
    try:
        sensitive = "PRIVATE-SYNTHETIC-CONTENT"
        def broken(*args):
            raise RuntimeError(sensitive)
        monkeypatch.setattr(run, "ingest", broken)
        response = upload(client, filename=sensitive + ".txt")
        rid = response.json()["id"]
        assert sensitive not in client.get(f"/analyses/{rid}").json()["error"]["message"]
        error = urllib.error.HTTPError("https://openrouter.ai", 401, "private", {},
                                      io.BytesIO(sensitive.encode()))
        monkeypatch.setattr(llm._OPENER, "open", mock.Mock(side_effect=error))
        monkeypatch.setenv("TEST_RUN_KEY", "synthetic-key-secret")
        with pytest.raises(llm.LLMError, match="HTTP 401") as returned:
            llm.chat("detect", [{"role": "user", "content": sensitive}], cfg=REMOTE)
        assert sensitive not in str(returned.value)
        assert sensitive not in logs.getvalue() and "synthetic-key-secret" not in logs.getvalue()
    finally:
        logger.removeHandler(handler)


def test_external_authorization_propagates_to_parallel_model_tasks(monkeypatch):
    monkeypatch.setenv("TEST_RUN_KEY", "synthetic-key")
    monkeypatch.setattr(llm, "concurrency", lambda _: 2)
    def check(_):
        with pytest.raises(llm.ProviderUnavailable, match="not authorized"):
            llm.chat("detect", [], cfg=REMOTE)
    token = llm.ALLOWED_REMOTE_PROVIDERS.set(())
    try:
        llm.map_calls("detect", check, [1, 2])
    finally:
        llm.ALLOWED_REMOTE_PROVIDERS.reset(token)
