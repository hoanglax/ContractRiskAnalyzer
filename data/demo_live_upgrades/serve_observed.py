"""Run the unmodified API and record synthetic-demo dispatch and selector events."""

import argparse
import json
import os
from pathlib import Path
from threading import Lock
import time
from urllib.parse import urlparse

parser = argparse.ArgumentParser()
parser.add_argument("--port", type=int, required=True)
parser.add_argument("--events", type=Path, required=True)
args = parser.parse_args()
lock = Lock()


def record(kind, **fields):
    with lock, args.events.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps({"kind": kind, **fields}, ensure_ascii=False) + "\n")


if os.environ.get("DEMO_OPENROUTER_ENV"):
    # Transfer only the credential required by the explicit OpenRouter profile.
    key = "OPENROUTER_API_KEY"
    if not os.getenv(key):
        for line in Path(os.environ["DEMO_OPENROUTER_ENV"]).read_text(encoding="utf-8-sig").splitlines():
            name, _, value = line.strip().removeprefix("export ").partition("=")
            if name.strip() == key:
                os.environ[key] = value.strip().strip('"\'')
                break

import uvicorn
from application.adapters import llm
from application.analysis import run
from application.main import app
from application.modules.heuristic_memory import HeuristicRetriever, retriever

real_chat = llm.chat
real_select = HeuristicRetriever.select
real_evidence = retriever.evidence
real_save = run._save


def save_with_windows_retry(record_data):
    """Retry the existing atomic save if an open Windows reader blocks replace."""
    for attempt in range(8):
        try:
            return real_save(record_data)
        except PermissionError as error:
            if getattr(error, "winerror", None) not in {5, 32} or attempt == 7:
                raise
            time.sleep(0.025 * (attempt + 1))


def chat(task, messages, **kwargs):
    name, profile = llm.profile_for(task, kwargs.get("cfg"))
    # No HTTP headers, environment values, provider error text or credentials.
    fields = {"task": task, "profile": name, "host": urlparse(profile["base_url"]).hostname,
              "model": profile.get("model")}
    record("chat_attempt", **fields, **({"messages": messages} if task == "explain" else {}))
    try:
        result = real_chat(task, messages, **kwargs)
    except Exception as error:
        record("chat_failed", **fields, error_type=type(error).__name__)
        raise
    record("chat_returned", **fields, returned_model=result.model,
           finish=result.finish_reason, seconds=result.seconds)
    return result


def select(self, **kwargs):
    codes = set(kwargs.get("risk_codes", ()))
    candidates = [{"id": entry.id, "status": entry.provenance.status}
                  for entry in self.knowledge.heuristics if codes.intersection(entry.risk_codes)]
    result = real_select(self, **kwargs)
    record("heuristic_select", codes=sorted(codes), taxonomy_overlaps=candidates,
           include_drafts=kwargs.get("include_drafts", False), selected=[hit.id for hit in result])
    return result


def evidence(entry, passages):
    result = real_evidence(entry, passages)
    record("heuristic_matcher", heuristic_id=entry.id, matched=bool(result))
    return result


llm.chat = chat
HeuristicRetriever.select = select
retriever.evidence = evidence
run._save = save_with_windows_retry
uvicorn.run(app, host="127.0.0.1", port=args.port)
