"""Exact-model OpenRouter acceptance with a one-shot, metered free quota."""
from __future__ import annotations

import datetime
import json
import os
from contextvars import ContextVar
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.error import HTTPError

from application.adapters import smoke_budget as budget

MODEL = "nvidia/nemotron-3.5-super-vl:free"
PROVIDER = "nvidia"
CATALOG = f"{budget.ENDPOINT}/models/{MODEL}/endpoints"
REQUIRED_PARAMETERS = {"max_tokens", "temperature", "reasoning", "response_format", "structured_outputs"}
LEDGER_NAME = ".release-free-smoke.sqlite3"
RUN: ContextVar[tuple[Path, str, str, int, str] | None] = ContextVar("free_smoke_run", default=None)
DETECTION_RESPONSE = {
    "type": "json_schema",
    "json_schema": {
        "name": "contract_risk_findings",
        "strict": True,
        "schema": {
            "type": "object",
            "properties": {"findings": {"type": "array", "items": {
                "type": "object",
                "properties": {
                    "code": {"type": "string"},
                    "kind": {"type": "string", "enum": ["present", "missing"]},
                    "quote": {"type": ["string", "null"]},
                    "issue": {"type": "string"},
                },
                "required": ["code", "kind", "quote", "issue"],
                "additionalProperties": False,
            }}},
            "required": ["findings"],
            "additionalProperties": False,
        },
    },
}


def enabled() -> bool:
    return os.environ.get("RELEASE_SMOKE_MODE") == "free"


def today() -> str:
    return datetime.datetime.now(datetime.timezone.utc).date().isoformat()


def quota() -> tuple[int, str]:
    day = os.environ.get("FREE_SMOKE_QUOTA_UTC_DATE")
    try:
        cap = int(os.environ.get("FREE_SMOKE_MAX_ATTEMPTS", "20"))
        remaining = int(os.environ.get("FREE_SMOKE_REMAINING_TODAY", ""))
    except ValueError:
        raise budget.BudgetError("Free smoke requires a verified remaining daily quota.") from None
    if day != today() or not 1 <= cap <= budget.MAX_ATTEMPTS or not 1 <= remaining <= 1000:
        raise budget.BudgetError("Free smoke requires a current UTC quota and valid positive attempt limits.")
    return min(cap, remaining), day


def _zero_prices(pricing: dict) -> bool:
    if not isinstance(pricing, dict) or not {"prompt", "completion"} <= pricing.keys():
        return False
    try:
        return all(type(price) in (str, int, float) and Decimal(str(price)).is_zero()
                   for field, price in pricing.items() if field != "discount")
    except InvalidOperation:
        return False


def verify_route(opener) -> str:
    """Read public metadata with the same no-redirect, no-proxy opener. No key is sent."""
    try:
        with opener.open(CATALOG, timeout=10) as response:
            data = json.load(response)["data"]
        if data["id"] == MODEL:
            for endpoint in data["endpoints"]:
                if (endpoint.get("model_id") == MODEL and endpoint.get("status") == 0
                        and endpoint.get("tag") == PROVIDER
                        and _zero_prices(endpoint.get("pricing"))
                        and REQUIRED_PARAMETERS <= set(endpoint["supported_parameters"])
                        and type(endpoint.get("max_completion_tokens")) is int
                        and endpoint["max_completion_tokens"] >= budget.MAX_OUTPUT_TOKENS):
                    return PROVIDER
    except HTTPError as exc:
        exc.close()
        raise budget.BudgetError("Free smoke could not read the exact model's endpoint catalog.") from None
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        raise budget.BudgetError("Free smoke could not verify the exact model's route and prices.") from None
    raise budget.BudgetError("Free smoke has no verified zero-price endpoint for " + MODEL + ".")


def bounded_request(base: str, body: dict, tag: str, *, task: str = "") -> dict:
    if base != budget.ENDPOINT or body.get("model") != MODEL:
        raise budget.BudgetError("Free smoke requires the exact OpenRouter free model.")
    if tag != PROVIDER:
        raise budget.BudgetError("Free smoke requires the verified NVIDIA route.")
    budget.validate_text_request(body)
    if "provider" in body:
        raise budget.BudgetError("Free smoke rejects configured provider routing overrides.")
    return {
        **body,
        "stream": False,
        "usage": {"include": True},
        "reasoning": {"enabled": False} if task == "detect" else {"effort": "low"},
        **({"response_format": DETECTION_RESPONSE} if task == "detect" else {}),
        "provider": {
            "only": [tag],
            "allow_fallbacks": False,
            "require_parameters": True,
            "max_price": {"prompt": 0, "completion": 0, "request": 0},
        },
    }


def reserve(path: Path, rid: str, _tag: str, admitted_limit: int, admitted_day: str) -> None:
    limit, day = quota()
    if not enabled() or day != admitted_day:
        raise budget.BudgetError("Free smoke quota expired or the acceptance mode changed.")
    budget.reserve_attempt(path, rid, 0, min(limit, admitted_limit))
