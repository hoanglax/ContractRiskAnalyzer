import io
import json
import urllib.error
from pathlib import Path
from unittest.mock import Mock

import pytest

from application.adapters import free_smoke as free, llm, smoke_budget as budget


@pytest.fixture
def claimed(tmp_path, monkeypatch):
    monkeypatch.setenv("RELEASE_SMOKE_MODE", "free")
    monkeypatch.setenv("FREE_SMOKE_QUOTA_UTC_DATE", free.today())
    monkeypatch.setenv("FREE_SMOKE_MAX_ATTEMPTS", "5")
    monkeypatch.setenv("FREE_SMOKE_REMAINING_TODAY", "3")
    monkeypatch.setenv("OPENROUTER_FREE_SMOKE_API_KEY", "test-only")
    monkeypatch.setenv("PIPELINE_LLM_CONFIG", str(Path(llm.CONFIG_DIR, "llm.openrouter.free.toml")))
    monkeypatch.setattr(llm, "_backoff", lambda *_: 0)
    path = tmp_path / free.LEDGER_NAME
    budget.provision(path)
    budget.claim_ledger(path, "test")
    limit, day = free.quota()
    lease = free.RUN.set((path, "test", "nvidia", limit, day))
    consent = llm.ALLOWED_REMOTE_PROVIDERS.set(("OpenRouter",))
    try:
        yield path
    finally:
        llm.ALLOWED_REMOTE_PROVIDERS.reset(consent)
        free.RUN.reset(lease)


def chat(**sampling):
    return llm.chat("detect", [{"role": "user", "content": "Synthetic."}], sampling=sampling)


@pytest.mark.parametrize("sampling", [
    {"model": budget.MODEL}, {"models": [budget.MODEL]},
    {"provider": {"allow_fallbacks": True}}, {"provider": {"only": ["paid"]}},
    {"plugins": [{"id": "web"}]},
])
def test_paid_routes_rejected_before_transport(claimed, monkeypatch, sampling):
    dispatch = Mock(side_effect=AssertionError("Unexpected transport"))
    monkeypatch.setattr(llm._OPENER, "open", dispatch)
    with pytest.raises(llm.ProviderUnavailable):
        chat(**sampling)
    dispatch.assert_not_called()


@pytest.mark.parametrize("endpoint", [
    None, {"model_id": budget.MODEL}, {"status": -1},
    {"tag": "nvidia/nvfp4"},
    {"supported_parameters": ["max_tokens", "temperature", "reasoning", "response_format"]},
    {"pricing": {"prompt": "0", "completion": "0.000001"}},
    {"pricing": {"prompt": "0", "completion": "0", "request": "0.2"}},
    {"pricing": {"prompt": "0", "completion": "0", "input_cache_write": "0.1"}},
    {"pricing": {}},
])
def test_catalog_requires_exact_live_zero_price_endpoint(endpoint):
    valid = {"model_id": free.MODEL, "status": 0, "pricing": {"prompt": "0", "completion": "0"},
             "supported_parameters": ["temperature", "max_tokens", "reasoning", "response_format", "structured_outputs"],
             "max_completion_tokens": 131072, "tag": "nvidia"}
    catalog = {"data": {"id": free.MODEL, "endpoints": [] if endpoint is None else [{**valid, **endpoint}]}}
    opener = Mock()
    opener.open.return_value = io.BytesIO(json.dumps(catalog).encode())
    with pytest.raises(budget.BudgetError, match="no verified zero-price endpoint"):
        free.verify_route(opener)
    opener.open.assert_called_once_with(free.CATALOG, timeout=10)


def test_stale_or_foreign_route_cannot_dispatch():
    with pytest.raises(budget.BudgetError, match="verified NVIDIA route"):
        free.bounded_request(budget.ENDPOINT, {"model": free.MODEL}, "google-ai-studio")


def test_concurrent_retries_and_later_calls_share_persistent_quota(claimed, monkeypatch):
    dispatch = Mock(side_effect=TimeoutError())
    monkeypatch.setattr(llm._OPENER, "open", dispatch)

    def request(_):
        with pytest.raises(llm.LLMError):
            chat()

    llm.map_calls("detect", request, range(8))
    assert dispatch.call_count == 3
    with pytest.raises(budget.AlreadyClaimed):
        budget.claim_ledger(claimed, "another")
    with pytest.raises(llm.ProviderUnavailable, match="exhausted"):
        chat()
    assert dispatch.call_count == 3


def test_expired_snapshot_and_mode_mismatch_are_blocked(claimed, monkeypatch):
    dispatch = Mock(side_effect=AssertionError("Unexpected transport"))
    monkeypatch.setattr(llm._OPENER, "open", dispatch)
    monkeypatch.setenv("FREE_SMOKE_QUOTA_UTC_DATE", "2000-01-01")
    with pytest.raises(llm.ProviderUnavailable):
        chat()
    monkeypatch.setenv("RELEASE_SMOKE_MODE", "0")
    with pytest.raises(llm.ProviderUnavailable):
        chat()
    dispatch.assert_not_called()


def test_provider_429_is_not_retried(claimed, monkeypatch):
    dispatch = Mock(side_effect=urllib.error.HTTPError(free.CATALOG, 429, "limited", {}, io.BytesIO()))
    monkeypatch.setattr(llm._OPENER, "open", dispatch)
    with pytest.raises(llm.LLMError, match="429"):
        chat()
    assert dispatch.call_count == 1
