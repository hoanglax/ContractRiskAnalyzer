"""Release citation verification against a reviewed source register and the active SQLite KB."""

import hashlib
import json
import logging
import sqlite3
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlsplit

REGISTER = Path(__file__).with_name("verified_passages.json")
POLICY = "verified_sources_v1"
log = logging.getLogger(__name__)
VN = timezone(timedelta(hours=7))


def load_register() -> dict:
    try:
        register = json.loads(REGISTER.read_text(encoding="utf-8-sig"))
        if not isinstance(register["sources"], dict) or not isinstance(register["passages"], list):
            raise ValueError("invalid register fields")
        return register
    except (OSError, ValueError, TypeError, KeyError):
        log.error("Legal grounding register unavailable or invalid")
        return {"sources": {}, "passages": []}


def verified_source(con: sqlite3.Connection, register: dict, *, chunk_id: int, law: str,
                    article: int, ref: str, text: str, on: date | None = None) -> dict | None:
    """Return source metadata only for an exact, in-window passage of an unambiguous version."""
    if type(chunk_id) is not int or type(article) is not int or not isinstance(text, str):
        return None
    # Register row IDs describe the reviewed snapshot. SQLite assigns different
    # row IDs when earlier instruments are added, so use the legal locator.
    entries = [entry for entry in register["passages"] if isinstance(entry, dict)
               and (entry.get("law"), entry.get("article"), entry.get("ref")) == (law, article, ref)]
    if len(entries) != 1:
        return None
    entry = entries[0]
    if entry.get("sha256") != hashlib.sha256(text.encode("utf-8")).hexdigest():
        return None
    source = register["sources"].get(law)
    if not isinstance(source, dict):
        return None
    try:
        keys = ("version", "document_number", "title", "official_url", "effective_from")
        if not all(isinstance(source[k], str) and source[k].strip() for k in keys):
            return None
        url = urlsplit(source["official_url"])
        if url.scheme != "https" or url.netloc not in {"vbpl.vn", "vanban.chinhphu.vn", "datafiles.chinhphu.vn"}:
            return None
        start = date.fromisoformat(source["effective_from"])
        end = date.fromisoformat(source["effective_until"]) if "effective_until" in source else None
    except (KeyError, TypeError, ValueError):
        return None
    day = on or datetime.now(VN).date()
    if not start <= day or (end is not None and day >= end):
        return None
    rows = con.execute(
        "SELECT c.id, c.text FROM chunks c JOIN articles a ON a.id = c.article_id "
        "WHERE a.law = ? AND a.dieu_no = ? AND c.ref = ? LIMIT 2", (law, article, ref),
    ).fetchall()
    if [tuple(row) for row in rows] != [(chunk_id, text)]:
        return None
    return {**source, "status": "text_verified"}
