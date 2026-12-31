"""FastAPI app for the Twilio Voice AI Hackathon entry "3 A.M. Senior".

Endpoints
  POST /twiml/incoming   → TwiML that connects the call to Conversation Relay (WebSocket /ws)
  POST /twiml/connect-action → called by <Connect action=...> when the relay session ends
  GET  /health
  WS   /ws               → Conversation Relay protocol (setup / prompt / interrupt / dtmf / end)
"""
from __future__ import annotations

import asyncio
import json
import logging
import os
from html import escape

from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, PlainTextResponse

from .agent import answer
from .persona import WELCOME_EN, WELCOME_KO
from . import store

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("three-am-senior")

app = FastAPI(title="3 A.M. Senior — Twilio Voice AI Hackathon")

LANG = os.environ.get("LANG_CODE", "en-US")


@app.get("/health")
def health() -> PlainTextResponse:
    return PlainTextResponse("ok")


@app.post("/twiml/incoming")
async def twiml_incoming() -> HTMLResponse:
    """TwiML returned when a caller dials our Twilio number."""
    ws_url = os.environ.get("PUBLIC_WS_URL", "wss://replace-me.example/ws")
    tts_provider = os.environ.get("TTS_PROVIDER", "Google")
    voice = os.environ.get("TTS_VOICE", "en-US-Chirp3-HD-Achernar")
    lang = LANG
    greeting = WELCOME_KO if lang.startswith("ko") else WELCOME_EN
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
  <Connect action="/twiml/connect-action">
    <ConversationRelay url="{escape(ws_url)}"
        welcomeGreeting="{escape(greeting)}"
        language="{escape(lang)}"
        ttsProvider="{escape(tts_provider)}"
        voice="{escape(voice)}"
        transcriptionLanguage="{escape(lang)}"
        interruptible="any"
        dtmfDetection="true" />
  </Connect>
</Response>"""
    return HTMLResponse(content=xml, media_type="text/xml")


@app.post("/twiml/connect-action")
async def connect_action(request: Request) -> HTMLResponse:
    """After a ConversationRelay session ends Twilio posts here. We just hang up politely."""
    log.info("connect-action: %s", dict(await request.form()))
    return HTMLResponse(
        '<?xml version="1.0" encoding="UTF-8"?><Response><Say voice="alice">Take care. Get some sleep.</Say><Hangup/></Response>',
        media_type="text/xml",
    )


@app.websocket("/ws")
async def relay_ws(ws: WebSocket) -> None:
    """Conversation Relay WebSocket handler.

    Twilio → us:  setup, prompt (voicePrompt, last), interrupt, dtmf, end, error
    us → Twilio:  {"type":"text","token":"...","last":true,"interruptible":true}
    """
    await ws.accept()
    session_id = ""
    caller = ""
    history: list[dict[str, str]] = []
    busy = asyncio.Lock()
    interrupted_reply = False

    async def speak(text: str) -> None:
        await ws.send_text(json.dumps({"type": "text", "token": text, "last": True, "interruptible": True}))

    try:
        while True:
            raw = await ws.receive_text()
            msg = json.loads(raw)
            mtype = msg.get("type")

            if mtype == "setup":
                session_id = msg.get("sessionId", "")
                caller = msg.get("from", "unknown")
                log.info("setup session=%s from=%s", session_id, caller)
                # The TwiML welcomeGreeting already played; give the LLM its own greeting context.
                continue

            if mtype == "interrupt":
                # Caller spoke over the TTS — Twilio will send the new prompt right after.
                interrupted_reply = True
                log.info("interrupt: %s", msg.get("utteranceUntilInterrupt"))
                continue

            if mtype == "dtmf":
                if msg.get("digit") == "1":
                    await speak("Okay. One thing only: what will you do instead tonight?")
                continue

            if mtype == "end":
                log.info("end: %s", session_id)
                break

            if mtype == "error":
                log.warning("relay error: %s", msg)
                continue

            if mtype != "prompt":
                continue

            utterance = (msg.get("voicePrompt") or "").strip()
            if not msg.get("last"):
                continue  # partial/interim transcript — wait for end of turn
            if not utterance:
                continue
            if busy.locked():
                # Previous turn still being generated (often because of an interrupt). Skip stale prompt.
                continue

            async with busy:
                interrupted_reply = False
                history.append({"role": "user", "content": utterance})
                try:
                    result = await asyncio.to_thread(answer, history, caller, session_id, LANG)
                except Exception as exc:  # keep the call alive on any LLM error
                    log.exception("agent error: %s", exc)
                    result = {"reply": "Sorry, I lost my train of thought. Say that again?"}
                reply = result["reply"]
                history.append({"role": "assistant", "content": reply})
                # keep the last ~12 turns so the prompt stays small
                del history[:-12]
                if not interrupted_reply:
                    await speak(reply)
                log.info("turn: user=%r reply=%r pact=%s", utterance, reply, result.get("pact"))
    except WebSocketDisconnect:
        log.info("ws disconnected session=%s", session_id)
    except Exception as exc:
        log.exception("ws error: %s", exc)
    finally:
        try:
            if history:
                store.add_episode(caller, " | ".join(f"{m['role']}: {m['content'][:80]}" for m in history[-4:]), session_id)
        except Exception:
            pass
