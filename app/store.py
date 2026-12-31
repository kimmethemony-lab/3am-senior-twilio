"""Tiny JSON-file store for pacts and call episodes (swap for SQLite/Postgres later)."""
from __future__ import annotations

import json
import os
import threading
import time
from pathlib import Path
from typing import Any

_LOCK = threading.Lock()
DATA_FILE = Path(os.environ.get("DATA_FILE", "./data/store.json"))


def _load() -> dict[str, Any]:
    try:
        with DATA_FILE.open("r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {"pacts": {}, "episodes": []}


def _save(data: dict[str, Any]) -> None:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = DATA_FILE.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    tmp.replace(DATA_FILE)


def add_pact(caller: str, promise: str, trigger: str = "", session_id: str = "") -> dict[str, Any]:
    with _LOCK:
        data = _load()
        pacts = data.setdefault("pacts", {}).setdefault(caller, [])
        pact = {
            "id": f"{int(time.time())}-{len(pacts) + 1}",
            "promise": promise.strip()[:200],
            "trigger": (trigger or "").strip()[:200],
            "createdAt": int(time.time()),
            "sessionId": session_id,
        }
        pacts.append(pact)
        _save(data)
        return pact


def list_pacts(caller: str, limit: int = 3) -> list[dict[str, Any]]:
    with _LOCK:
        data = _load()
        return list(reversed(data.get("pacts", {}).get(caller, [])))[:limit]


def add_episode(caller: str, summary: str, session_id: str = "") -> None:
    with _LOCK:
        data = _load()
        data.setdefault("episodes", []).append(
            {"caller": caller, "summary": summary[:400], "createdAt": int(time.time()), "sessionId": session_id}
        )
        _save(data)


def memory_block_for(caller: str, lang: str = "en-US") -> str:
    """Text dropped into the system prompt so the persona remembers previous pacts."""
    pacts = list_pacts(caller)
    if not pacts:
        return "(no previous calls — this is their first time)" if lang.startswith("en") else "(이전 통화 없음 — 처음 거는 사람)"
    lines = []
    for p in pacts:
        when = time.strftime("%Y-%m-%d", time.localtime(p["createdAt"]))
        if lang.startswith("en"):
            lines.append(f"- {when}: promised \"{p['promise']}\" (trigger: {p.get('trigger') or 'unknown'})")
        else:
            lines.append(f"- {when}: \"{p['promise']}\" 약속함 (충동 시점: {p.get('trigger') or '미상'})")
    return "\n".join(lines)
