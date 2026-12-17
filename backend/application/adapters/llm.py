"""One place that talks to a chat-completions API. Settings come from backend/llm.toml (see llm.example.toml),
PIPELINE_LLM_CONFIG, or the built-in default (the local 27B on :9876). Stdlib only.

    from application.adapters.llm import chat
    r = chat("structure_fallback", [{"role": "user", "content": "..."}])
    r.text, r.finish_reason, r.usage, r.profile, r.model, r.seconds

Contract text is private: a profile whose host is not this machine is refused unless it sets allow_remote = true.
Transient failures (429, 5xx, timeouts) are retried with backoff (`retries` per profile). `max_concurrency` per
profile says how many calls the pipeline may have in flight at once (1 for a one-slot local server)."""
from __future__ import annotations

import json
import logging
import os
import time
import tomllib
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from contextvars import ContextVar, copy_context
from dataclasses import dataclass, field
from pathlib import Path

from application.adapters import free_smoke, smoke_budget

log = logging.getLogger(__name__)

CONFIG_DIR = Path(__file__).resolve().parents[2]
DEFAULT = {
    "default_profile": "local27b",
    "tasks": {},
    "profiles": {"local27b": {
        "base_url": "http://127.0.0.1:9876/v1", "model": "local", "timeout_s": 600, "allow_remote": False,
        "sampling": {"temperature": 0, "max_tokens": 3000},
        "extra_body": {"chat_template_kwargs": {"enable_thinking": False}}}},
}
_LOCAL_HOSTS = {"127.0.0.1", "localhost", "::1", "0.0.0.0"}
ALLOWED_REMOTE_PROVIDERS: ContextVar[tuple[str, ...] | None] = ContextVar("allowed_remote_providers", default=None)


RETRIES = 3                                  # per call, for the transient failures below; a profile can set "retries"
RETRY_STATUS = {429, 500, 502, 503, 504}     # rate limit, overload, gateway: worth waiting for; other 4xx are not
BACKOFF = (2, 6, 15)                         # seconds before retry 1, 2, 3 (then the last value)


def _backoff(attempt: int, retry_after: str | None) -> float:
    """The server's Retry-After (seconds, capped at 60) when it gives one, else the fixed schedule."""
    try:
        if retry_after is not None:
            return min(60.0, max(0.0, float(retry_after)))
    except ValueError:
        pass
    return float(BACKOFF[min(attempt, len(BACKOFF) - 1)])


class LLMError(Exception):
    pass


class ProviderUnavailable(LLMError):
    pass


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}), _NoRedirect())


@dataclass
class LLMResult:
    text: str
    finish_reason: str | None
    usage: dict
    profile: str
    model: str
    raw: dict = field(default_factory=dict, repr=False)
    seconds: float = 0.0                     # wall time of the call, retries and backoff included


def config_path() -> Path | None:
    p = os.environ.get("PIPELINE_LLM_CONFIG")
    if p:
        return Path(p)
    p = CONFIG_DIR / "llm.toml"
    return p if p.exists() else None


def load_config() -> dict:
    p = config_path()
    if p is None:
        return DEFAULT
    try:
        cfg = tomllib.loads(p.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError):
        raise ProviderUnavailable("Model configuration is missing or invalid.") from None
    if not cfg.get("profiles"):
        raise ProviderUnavailable("No model profiles configured.")
    return cfg


def profile_for(task: str, cfg: dict | None = None) -> tuple[str, dict]:
    cfg = cfg or load_config()
    name = cfg.get("tasks", {}).get(task) or cfg.get("default_profile")
    prof = cfg.get("profiles", {}).get(name)
    if prof is None:
        raise LLMError(f"task {task!r}: profile {name!r} is not defined")
    if "base_url" not in prof:
        raise LLMError(f"profile {name!r}: base_url missing")
    return name, prof


def concurrency(task: str) -> int:
    """How many calls for `task` may run at once: the profile's max_concurrency, default 1."""
    try:
        return max(1, int(profile_for(task)[1].get("max_concurrency", 1)))
    except (LLMError, ValueError):
        return 1


def map_calls(task: str, fn, items, *, with_inputs: bool = False) -> list:
    """fn over items, up to concurrency(task) at a time, results in input order. fn does the model call(s).
    `items` may be a generator: it is consumed in this thread, and each item is handed to the pool as soon as it
    is produced, so slow preparation overlaps the calls. with_inputs=True returns [(item, result)]."""
    n = concurrency(task)
    if n == 1:
        pairs = [(x, fn(x)) for x in items]
    else:
        with ThreadPoolExecutor(max_workers=n, thread_name_prefix=task) as pool:
            futs = [(x, pool.submit(copy_context().run, fn, x)) for x in items]
            pairs = [(x, f.result()) for x, f in futs]
    return pairs if with_inputs else [r for _, r in pairs]


def is_local(base_url: str) -> bool:
    return (urllib.parse.urlparse(base_url).hostname or "") in _LOCAL_HOSTS


def connection(profile: dict, *, require_credentials: bool = True) -> tuple[str, str, str, bool]:
    """Validate transport and credentials without opening a network connection."""
    base = profile.get("base_url", "")
    try:
        url = urllib.parse.urlsplit(base)
        host = url.hostname
        _ = url.port
    except (ValueError, TypeError, AttributeError):
        raise ProviderUnavailable("Model endpoint is invalid.") from None
    if not host or url.username or url.password or url.query or url.fragment or url.scheme not in {"http", "https"}:
        raise ProviderUnavailable("Model endpoint is invalid.")
    external = not is_local(base)
    if external and (not profile.get("allow_remote") or url.scheme != "https"):
        raise ProviderUnavailable("External processing requires HTTPS and allow_remote.")
    env_name = profile.get("api_key_env")
    key = profile.get("api_key") or (os.environ.get(env_name, "") if env_name else "")
    if require_credentials and (env_name or host == "openrouter.ai") and not key.strip():
        raise ProviderUnavailable("Model credentials are missing.")
    return base.rstrip("/"), key, "OpenRouter" if host == "openrouter.ai" else host, external


def json_bytes(value) -> bytes:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")


def validate_free_profile(profile: dict) -> None:
    if (profile.get("base_url") != smoke_budget.ENDPOINT or profile.get("model") != free_smoke.MODEL
            or profile.get("api_key_env") != "OPENROUTER_FREE_SMOKE_API_KEY" or profile.get("api_key")):
        raise smoke_budget.BudgetError("Free smoke requires the dedicated OpenRouter free profile.")


def chat(task: str, messages: list[dict], *, sampling: dict | None = None, cfg: dict | None = None,
         on_dispatch=None) -> LLMResult:
    name, prof = profile_for(task, cfg)
    base, key, provider, external = connection(prof)
    authorized = ALLOWED_REMOTE_PROVIDERS.get()
    if external and authorized is not None and provider not in authorized:
        raise ProviderUnavailable("External processing was not authorized for this provider.")
    body = {"model": prof.get("model", "local"), "messages": messages,
            **prof.get("sampling", {}), **prof.get("extra_body", {}), **(sampling or {})}
    lease = smoke_budget.RUN.get()
    free_lease = free_smoke.RUN.get()
    if (free_smoke.enabled() or free_lease is not None
            or free_smoke.MODEL in (prof.get("model"), body.get("model"))):
        try:
            if not free_smoke.enabled() or free_lease is None or lease is not None or not authorized or "OpenRouter" not in authorized:
                raise smoke_budget.BudgetError("Free smoke requires an explicitly claimed and consented analysis.")
            validate_free_profile(prof)
            body = free_smoke.bounded_request(base, body, free_lease[2], task=task)
        except smoke_budget.BudgetError as exc:
            raise ProviderUnavailable(str(exc)) from None
    elif smoke_budget.enabled() or lease is not None:
        try:
            smoke_budget.require_billing_bound()
            if lease is None:
                raise smoke_budget.BudgetError("Release smoke requires a claimed analysis.")
            body = smoke_budget.bounded_request(base, body)
        except smoke_budget.BudgetError as exc:
            raise ProviderUnavailable(str(exc)) from None
    headers = {"Content-Type": "application/json", **({"Authorization": f"Bearer {key}"} if key else {})}
    try:
        req = urllib.request.Request(base + "/chat/completions", json_bytes(body), headers)
    except (TypeError, ValueError):
        raise LLMError("Model request could not be serialized.") from None
    t = time.monotonic()
    log.debug("%s -> %s %s: %d messages, %d chars", task, name, body["model"], len(messages),
              sum(len(m.get("content") or "") for m in messages))
    retries = int(prof.get("retries", RETRIES))
    for attempt in range(retries + 1):
        try:
            try:
                if free_lease is not None:
                    free_smoke.reserve(*free_lease)
                elif lease is not None:
                    smoke_budget.reserve(*lease, smoke_budget.ATTEMPT_MICRODOLLARS)
            except smoke_budget.BudgetError as exc:
                raise ProviderUnavailable(str(exc)) from None
            if on_dispatch is not None:
                on_dispatch()
            with _OPENER.open(req, timeout=prof.get("timeout_s", 600)) as r:
                out = json.load(r)
            break
        except urllib.error.HTTPError as e:
            err, transient = LLMError(f"Model service returned HTTP {e.code}."), e.code in RETRY_STATUS
            if free_lease is not None and e.code == 429:
                transient = False
            wait_hint = e.headers.get("Retry-After") if e.headers else None
            what = f"HTTP {e.code}"
            e.close()
        except (urllib.error.URLError, OSError, TimeoutError, json.JSONDecodeError) as e:
            err, transient, wait_hint, what = LLMError("Model service could not be reached or returned invalid data."), True, None, type(e).__name__
        if not transient or attempt == retries:
            log.warning("%s -> %s %s: %s after %.1fs%s", task, name, body["model"], what, time.monotonic() - t,
                        f", gave up after {attempt + 1} tries" if transient else "")
            raise err
        wait = _backoff(attempt, wait_hint)
        log.warning("%s -> %s %s: %s, retry %d/%d in %.0fs", task, name, body["model"], what, attempt + 1, retries, wait)
        time.sleep(wait)
    try:
        ch = out["choices"][0]
        finish = ch.get("finish_reason")
        finish = finish if finish in (None, "stop", "length", "content_filter", "tool_calls", "error") else "other"
        usage = out.get("usage")
        usage = {key: value for key, value in usage.items() if type(value) in (int, float)} if isinstance(usage, dict) else {}
        res = LLMResult(ch["message"]["content"] or "", finish, usage, name, body["model"], out,
                        round(time.monotonic() - t, 1))
    except (KeyError, IndexError, TypeError) as e:
        log.warning("%s -> %s %s: unexpected response shape", task, name, body["model"])
        raise LLMError(f"{name}: unexpected response shape") from e
    u = res.usage or {}
    log.info("%s completed in %.1fs, tokens in=%s out=%s%s", task, res.seconds,
             u.get("prompt_tokens") if type(u.get("prompt_tokens")) is int else "?",
             u.get("completion_tokens") if type(u.get("completion_tokens")) is int else "?",
             f", cost ${u['cost']:.5f}" if isinstance(u.get("cost"), (int, float)) else "")
    return res
