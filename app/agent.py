"""LLM orchestrator: takes the conversation so far, returns the reply + tool decisions.

Uses any OpenAI-compatible /chat/completions endpoint (OpenAI, Groq, OpenRouter, Gemini compat...).
Kept deliberately small — the hackathon scaffold only needs one JSON-mode call per caller turn.
"""
from __future__ import annotations

import json
import os
from typing import Any

import requests

from .persona import PERSONA_EN, PERSONA_KO
from . import store, tools


def _system_prompt(caller: str, lang: str) -> str:
    memory = store.memory_block_for(caller, lang)
    template = PERSONA_KO if lang.startswith("ko") else PERSONA_EN
    return template.replace("{memory}", memory)


def _chat(messages: list[dict[str, str]]) -> str:
    base = os.environ.get("LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    key = os.environ.get("LLM_API_KEY", "")
    model = os.environ.get("LLM_MODEL", "gpt-4o-mini")
    resp = requests.post(
        f"{base}/chat/completions",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        json={
            "model": model,
            "messages": messages,
            "temperature": 0.8,
            "max_tokens": 220,
            "response_format": {"type": "json_object"},
        },
        timeout=20,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]


def answer(history: list[dict[str, str]], caller: str, session_id: str, lang: str) -> dict[str, Any]:
    """history = [{"role": "user"|"assistant", "content": "..."}] (no system message)."""
    messages = [{"role": "system", "content": _system_prompt(caller, lang)}, *history]
    raw = _chat(messages)
    try:
        data = json.loads(raw)
    except Exception:
        # If the model broke JSON mode, still say something on the phone.
        return {"reply": raw.strip()[:400] or "Sorry — say that again?", "pact": None, "sms_sent": None}

    reply = str(data.get("reply") or "").strip() or "Go on."
    pact = data.get("save_pact")
    saved = None
    sms_sid = None
    if isinstance(pact, dict) and str(pact.get("promise", "")).strip():
        saved = tools.save_pact(
            caller,
            str(pact.get("promise"))[:200],
            str(pact.get("trigger") or "")[:200],
            session_id,
        )
        if data.get("send_sms"):
            sms_sid = tools.send_pact_sms(caller, saved["promise"], lang)
    return {"reply": reply, "pact": saved, "sms_sent": sms_sid}

