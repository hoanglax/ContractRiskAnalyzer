import io
import json
import sqlite3
import threading
import urllib.error
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from contextvars import copy_context
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from application.adapters import llm, smoke_budget as budget
from application.analysis import run
from application.main import app


MESSAGES = [{"role": "user", "content": "Synthetic contract."}]
PROFILE = {
    "base_url": budget.ENDPOINT, "model": budget.MODEL, "allow_remote": True,
    "api_key": "synthetic-test-only", "max_concurrency": 16,
    "sampling": {"max_tokens": 6000},
}
CONFIG = {"default_profile": "smoke", "profiles": {"smoke": PROFILE}}


def state(path):
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        return db.execute("SELECT run_id, attempts, reserved FROM budget").fetchone()


def response():
    return io.BytesIO(json.dumps({"choices": [{"message": {"content": "Mock reply"}}]}).encode())


@pytest.fixture(autouse=True)
def transport(monkeypatch):
    opener = Mock(side_effect=AssertionError("Unexpected model transport"))
    monkeypatch.setattr(llm._OPENER, "open", opener)
    monkeypatch.setattr(llm, "_backoff", lambda *_: 0)
    monkeypatch.setattr(llm, "load_config", lambda: CONFIG)
    return opener


@pytest.fixture
def prepared(tmp_path, monkeypatch):
    monkeypatch.setenv("RELEASE_SMOKE_MODE", "1")
    monkeypatch.setenv("RUN_TRACE_MODE", "metadata")
    monkeypatch.setattr(budget, "require_billing_bound", lambda: None)  # mock billing proof only
    monkeypatch.setattr(run, "RUNS_DIR", tmp_path)
    path = tmp_path / budget.LEDGER_NAME
    budget.provision(path)
    return path


@pytest.fixture
def claimed(prepared):
    budget.claim(prepared, "synthetic")
    token = budget.RUN.set((prepared, "synthetic"))
    try:
        yield prepared
    finally:
        budget.RUN.reset(token)


@pytest.mark.parametrize("mode", ["1", "typo"])
def test_unverified_live_path_blocks_api_and_direct_transport(mode, tmp_path, monkeypatch, transport):
    monkeypatch.setenv("RELEASE_SMOKE_MODE", mode)
    monkeypatch.setattr(run, "RUNS_DIR", tmp_path)
    client = TestClient(app, base_url="http://127.0.0.1")
    result = client.post("/analyses", files={"file": ("smoke.txt", b"Synthetic contract.")},
                         headers={"X-Contract-Processing": "external"})
    assert result.status_code == 503
    assert "Release smoke" in result.json()["detail"]
    with pytest.raises(llm.ProviderUnavailable, match="Release smoke"):
        llm.chat("detect", MESSAGES)
    transport.assert_not_called()
    assert not list(tmp_path.iterdir())


def test_disabled_behavior(monkeypatch, transport):
    monkeypatch.setenv("RELEASE_SMOKE_MODE", "0")
    transport.side_effect = lambda *args, **kwargs: response()
    assert llm.chat("detect", MESSAGES).text == "Mock reply"
    assert "provider" not in json.loads(transport.call_args.args[0].data)


def test_one_claim_even_when_admissions_race(prepared):
    start = threading.Barrier(8)

    def claim(index):
        start.wait()
        try:
            budget.claim(prepared, str(index))
        except budget.AlreadyClaimed:
            return False
        return True

    with ThreadPoolExecutor(max_workers=8) as pool:
        assert sum(pool.map(claim, range(8))) == 1


def test_attempt_limit_before_transport_under_concurrency(claimed, monkeypatch, transport):
    # Isolate the attempt cap at a synthetic lower price.
    monkeypatch.setattr(budget, "ATTEMPT_MICRODOLLARS", 1)
    transport.side_effect = lambda *args, **kwargs: response()

    def attempt(_):
        try:
            return llm.chat("detect", MESSAGES).text
        except llm.ProviderUnavailable:
            return None

    results = llm.map_calls("detect", attempt, range(150))
    assert results.count("Mock reply") == transport.call_count == 100
    assert state(claimed) == ("synthetic", 100, 100)


def test_exact_dollar_boundary(claimed):
    budget.reserve(claimed, "synthetic", 999_999)
    budget.reserve(claimed, "synthetic", 1)
    with pytest.raises(budget.BudgetError):
        budget.reserve(claimed, "synthetic", 1)
    assert state(claimed) == ("synthetic", 2, 1_000_000)


def test_in_flight_cost_limit_and_missing_usage(claimed, transport):
    condition = threading.Condition()
    release = threading.Event()
    entered = rejected = 0

    def open_request(request, **kwargs):
        nonlocal entered
        body = json.loads(request.data)
        assert body["max_tokens"] == 8000
        assert body["provider"]["allow_fallbacks"] is False
        assert body["provider"]["max_price"] == {"prompt": 0.15, "completion": 0.50, "request": 0}
        with condition:
            entered += 1
            condition.notify_all()
        assert release.wait(timeout=15)
        return response()

    def attempt(_):
        nonlocal rejected
        try:
            llm.chat("detect", MESSAGES, sampling={"max_tokens": 8000})
        except llm.ProviderUnavailable:
            with condition:
                rejected += 1
                condition.notify_all()

    transport.side_effect = open_request
    with ThreadPoolExecutor(max_workers=1) as driver:
        pending = driver.submit(copy_context().run, llm.map_calls, "detect", attempt, range(16))
        try:
            with condition:
                assert condition.wait_for(lambda: rejected == 11, timeout=10)
                assert condition.wait_for(lambda: entered == 5, timeout=10)
                assert transport.call_count == 5
                assert state(claimed) == ("synthetic", 5, 850_000)
        finally:
            release.set()
        pending.result(timeout=15)
    with pytest.raises(llm.ProviderUnavailable, match="exhausted"):
        llm.chat("detect", MESSAGES)
    assert transport.call_count == 5


def test_retries_and_unknown_transport_cost_remain_reserved(claimed, transport):
    budget.reserve(claimed, "synthetic", 500_000)
    transport.side_effect = [
        TimeoutError(), urllib.error.HTTPError(budget.ENDPOINT, 503, "busy", {}, io.BytesIO()),
        AssertionError("Retry would overspend"),
    ]
    with pytest.raises(llm.ProviderUnavailable, match="exhausted"):
        llm.chat("detect", MESSAGES)
    assert transport.call_count == 2
    assert state(claimed) == ("synthetic", 3, 840_000)


def test_attempt_100_can_fail_but_retry_101_never_dispatches(claimed, monkeypatch, transport):
    monkeypatch.setattr(budget, "ATTEMPT_MICRODOLLARS", 1)
    for _ in range(99):
        budget.reserve(claimed, "synthetic", 1)
    transport.side_effect = TimeoutError()
    with pytest.raises(llm.ProviderUnavailable, match="exhausted"):
        llm.chat("detect", MESSAGES)
    assert transport.call_count == 1
    assert state(claimed) == ("synthetic", 100, 100)


@pytest.mark.parametrize("options", [{"max_tokens": 8001}, {"plugins": []}, {"models": ["fallback"]}])
def test_unbounded_request_shape_is_rejected(claimed, transport, options):
    with pytest.raises(llm.ProviderUnavailable):
        llm.chat("detect", MESSAGES, sampling=options)
    transport.assert_not_called()
    assert state(claimed) == ("synthetic", 0, 0)


def test_restart_and_deletion_never_reset_or_replay(prepared, transport):
    rid = run.create(b"Synthetic contract.", "smoke.txt")
    budget.reserve(prepared, rid, budget.ATTEMPT_MICRODOLLARS)
    run.recover()
    assert run.analyze(rid)["error"]["code"] == "interrupted"
    run.delete(rid)
    with pytest.raises(FileExistsError):
        budget.provision(prepared)
    with pytest.raises(budget.AlreadyClaimed):
        run.create(b"Second synthetic contract.", "second.txt")
    assert state(prepared) == (rid, 1, 170_000)
    transport.assert_not_called()


def test_missing_ledger_fails_closed(tmp_path):
    missing = tmp_path / budget.LEDGER_NAME
    with pytest.raises(budget.BudgetError, match="missing or unavailable"):
        budget.reserve(missing, "synthetic", 1)
    assert not missing.exists()
