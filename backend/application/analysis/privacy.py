"""Configuration and safe diagnostic projections for private analysis runs."""

import os


def nonnegative(name: str, default: int) -> int:
    try:
        value = int(os.environ.get(name, default))
    except ValueError:
        raise ValueError(f"{name} must be a nonnegative integer") from None
    if value < 0:
        raise ValueError(f"{name} must be a nonnegative integer")
    return value


def upload_limit() -> int:
    value = nonnegative("UPLOAD_MAX_BYTES", 10 * 1024 * 1024)
    if not value:
        raise ValueError("UPLOAD_MAX_BYTES must be positive")
    return value


def retention_days() -> int:
    return nonnegative("RUN_RETENTION_DAYS", 0)


def trace_mode() -> str:
    mode = os.environ.get("RUN_TRACE_MODE", "metadata").strip().lower()
    if mode not in {"off", "metadata", "full"}:
        raise ValueError("RUN_TRACE_MODE must be off, metadata or full")
    return mode


def attempt_metadata(attempt: dict) -> dict:
    fields = ("finish", "usage", "model", "seconds", "kept", "group", "codes", "context_packet",
              "prompt_bytes", "repair", "response_issue")
    return {key: attempt[key] for key in fields if key in attempt}


def trace_metadata(trace: dict) -> dict:
    fields = ("run_id", "codes", "mode", "packet_sent", "packet_status", "fallback_reason",
              "selection_status", "selected_text_bytes", "full_prompt_bytes", "legacy_prompt_bytes",
              "skip_reason", "dispatch_attempted", "dispatch_outcome", "prompt_allowance",
              "contract_budget_bytes", "packed_clause_ids", "document_sha256", "message_sha256")
    return {key: trace[key] for key in fields if key in trace}
