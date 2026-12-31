"""Tool implementations called from agent.py after each LLM turn."""
from __future__ import annotations

import os

from . import store


def save_pact(caller: str, promise: str, trigger: str = "", session_id: str = "") -> dict:
    return store.add_pact(caller, promise, trigger, session_id)


def list_pacts(caller: str, limit: int = 3) -> list[dict]:
    return store.list_pacts(caller, limit)


def send_pact_sms(to: str, promise: str, lang: str = "en-US") -> str | None:
    """Send the caller their pact via Twilio Messages API. Returns the message SID or None."""
    sid = os.environ.get("TWILIO_ACCOUNT_SID")
    token = os.environ.get("TWILIO_AUTH_TOKEN")
    from_number = os.environ.get("TWILIO_PHONE_NUMBER")
    if not (sid and token and from_number):
        return None
    try:
        from twilio.rest import Client  # imported lazily so local dev without twilio pkg still runs
    except Exception:
        return None
    body = (
        f"Your 3 A.M. pact: \"{promise}\". Keep it tonight. — Dokyung"
        if lang.startswith("en")
        else f"[3시의 선배] 오늘의 약속: \"{promise}\". 오늘 밤만은 지켜. — 도경"
    )
    try:
        msg = Client(sid, token).messages.create(body=body[:1600], from_=from_number, to=to)
        return msg.sid
    except Exception:
        return None
