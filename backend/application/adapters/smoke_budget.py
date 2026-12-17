"""A one-shot release smoke ledger. All amounts are integer USD microdollars."""
from __future__ import annotations

import os
import sqlite3
from contextlib import closing, contextmanager
from contextvars import ContextVar
from pathlib import Path

MAX_ATTEMPTS = 100
MAX_MICRODOLLARS = 1_000_000
MAX_OUTPUT_TOKENS = 8000
INPUT_TOKEN_BOUND = 1_048_576
PROMPT_USD_PER_MILLION = 0.15
OUTPUT_USD_PER_MILLION = 0.50
ATTEMPT_MICRODOLLARS = 170_000  # round up full-context input + capped output at the routing price limits
ENDPOINT = "https://openrouter.ai/api/v1"
MODEL = "z-ai/glm-5.3-flash:nitro"
LEDGER_NAME = ".release-smoke.sqlite3"
ATTEMPT_DENIED = "Release smoke attempt or cost budget exhausted, or analysis is unclaimed."
RUN: ContextVar[tuple[Path, str] | None] = ContextVar("release_smoke_run", default=None)


class BudgetError(Exception):
    pass


class AlreadyClaimed(BudgetError):
    pass


def enabled() -> bool:
    return os.environ.get("RELEASE_SMOKE_MODE", "0") != "0"


def require_billing_bound() -> None:
    if os.environ.get("RELEASE_SMOKE_MODE") != "1":
        raise BudgetError("Release smoke mode requires RELEASE_SMOKE_MODE=1.")
    # Routing filters and response usage cannot establish a binding total charge per attempt.
    raise BudgetError("Release smoke blocked: a provider-enforceable USD 1.00 billing bound is unverified.")


def provision(path: Path) -> None:
    """Explicitly provision a new ledger. Never replace an existing file, even after failure."""
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    os.close(fd)
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("PRAGMA synchronous=EXTRA")
        db.execute(f"""CREATE TABLE budget (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            run_id TEXT,
            attempts INTEGER NOT NULL CHECK (attempts BETWEEN 0 AND {MAX_ATTEMPTS}),
            reserved INTEGER NOT NULL CHECK (reserved BETWEEN 0 AND {MAX_MICRODOLLARS})
        ) STRICT""")
        db.execute("INSERT INTO budget VALUES (1, NULL, 0, 0)")


@contextmanager
def _write(path: Path):
    try:
        with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=rw", uri=True, timeout=10)) as db, db:
            db.execute("PRAGMA synchronous=EXTRA")
            db.execute("BEGIN IMMEDIATE")
            yield db
    except (OSError, sqlite3.Error):
        raise BudgetError("Release smoke ledger is missing or unavailable.") from None


def claim(path: Path, rid: str) -> None:
    require_billing_bound()
    claim_ledger(path, rid)


def claim_ledger(path: Path, rid: str) -> None:
    with _write(path) as db:
        row = db.execute("SELECT run_id, attempts, reserved FROM budget WHERE id = 1").fetchone()
        if row is None:
            raise BudgetError("Release smoke ledger is uninitialized.")
        if row != (None, 0, 0):
            raise AlreadyClaimed("This release smoke ledger has already been claimed.")
        db.execute("UPDATE budget SET run_id = ? WHERE id = 1", (rid,))


def reserve(path: Path, rid: str, microdollars: int) -> None:
    if type(microdollars) is not int or microdollars <= 0:
        raise BudgetError("Release smoke reservation is invalid.")
    reserve_attempt(path, rid, microdollars, MAX_ATTEMPTS)


def reserve_attempt(path: Path, rid: str, microdollars: int, limit: int) -> None:
    with _write(path) as db:
        updated = db.execute(
            """UPDATE budget SET attempts = attempts + 1, reserved = reserved + ?
               WHERE id = 1 AND run_id = ? AND attempts < ? AND reserved <= ?""",
            (microdollars, rid, limit, MAX_MICRODOLLARS - microdollars),
        )
        if updated.rowcount != 1:
            raise BudgetError(ATTEMPT_DENIED)


def bounded_request(base: str, body: dict) -> dict:
    if base != ENDPOINT or body.get("model") != MODEL:
        raise BudgetError("Release smoke requires the bundled OpenRouter model.")
    validate_text_request(body)
    return {
        **body,
        "stream": False,
        "usage": {"include": True},
        "reasoning": {"effort": "low"},
        "provider": {
            "only": ["deepinfra"],
            "allow_fallbacks": False,
            "require_parameters": True,
            "max_price": {"prompt": PROMPT_USD_PER_MILLION, "completion": OUTPUT_USD_PER_MILLION, "request": 0},
        },
    }


def validate_text_request(body: dict) -> None:
    messages = body.get("messages")
    if not isinstance(messages, list) or not all(
        isinstance(message, dict) and message.keys() == {"role", "content"}
        and message["role"] in ("system", "user", "assistant") and isinstance(message["content"], str)
        for message in messages
    ):
        raise BudgetError("Release smoke supports text-only chat messages.")
    output = body.get("max_tokens")
    if type(output) is not int or not 1 <= output <= MAX_OUTPUT_TOKENS:
        raise BudgetError("Release smoke output token limit is invalid.")
    if body.keys() - {"model", "messages", "max_tokens", "temperature", "provider", "usage", "reasoning"}:
        raise BudgetError("Release smoke request contains unsupported options.")
