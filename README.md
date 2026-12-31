# 3 A.M. Senior — a Voice-First NPC that talks you out of texting your ex

Submission for **Twilio Voice AI Hackathon** (Track 2: The Voice-First NPC), deadline **Jan 25, 2027 5:00 PM PT**.
Status: **code scaffold + submission draft + demo script ready. Not yet registered / not yet deployed.**

> **One-line pitch:** When it's 2 a.m. and your thumb is hovering over "Send", call the blunt-but-warm senior who has made every mistake before you — he listens, pushes back, remembers your last promise, and texts you a 3 a.m. pact you can actually keep.

---

## Why judges will remember it

| Judging criterion | How this project answers it |
| --- | --- |
| Technological Implementation | Real-time voice via Twilio **Conversation Relay** (WebSocket), LLM orchestrator with **tool calls**: `save_pact`, `list_pacts`, `send_pact_sms`; caller memory across calls; interruption-safe turn handling. |
| Design | A distinct **persona** (도경 선배 / *Dokyung, the 3 A.M. Senior*) with rules for rhythm, one-question-at-a-time, humor and never shaming. Short turns built for phone hearing, not for chat. |
| Potential Impact | Stops impulsive late-night messages. Habit-loop design (trigger → ritual → promise → SMS nudge). Easy to imagine as a youth-counselling hotline run by a district or university. |
| Innovation / Idea | Track 2 explicitly asks for a *memorable character people want to call back*. He remembers your previous promise and calls you out on it — that is the "call-back" factor. |
| Presentation | 3-minute demo that shows a **live call working in the first 15 seconds**, then the mechanism (tools, SMS, memory). |

---

## Architecture

```
 Caller ──(phone call)──▶ Twilio Phone Number
                               │  POST /twiml/incoming  (TwiML)
                               ▼
                 <Connect><ConversationRelay url="wss://.../ws"
                     language="en-US" interruptible="any" .../>
                               │
                               │ WebSocket JSON
                               ▼
                ┌──────────────────────────────────────┐
                │  Our app (FastAPI + websockets)       │
                │   /ws  ← setup / prompt / interrupt   │
                │   → text tokens back to Twilio TTS    │
                │                                       │
                │  agent.py → LLM (OpenAI-compatible)   │
                │     ↳ tools.py                        │
                │        • save_pact()  → store.py      │
                │        • list_pacts()                 │
                │        • send_pact_sms() → Twilio API │
                └──────────────────────────────────────┘
```

* Twilio handles STT / TTS / turn-taking (Conversation Relay).
* We bring the persona + brain (LLM) + memory (JSON file store, swap for SQLite/Postgres later).
* Each LLM turn returns strict JSON so tool calls are deterministic:
  `{"reply": "...", "save_pact": {"promise": "...", "trigger": "..."} | null, "send_sms": true|false}`

## Repo layout

```
app/
  main.py        FastAPI app: /twiml/incoming, /twiml/connect-action, /health, WS /ws
  persona.py     System prompts (English + Korean)
  agent.py       LLM call (OpenAI-compatible /chat/completions, JSON mode)
  tools.py       save_pact / list_pacts / send_pact_sms
  store.py       Tiny JSON-file store: pacts + episodes keyed by caller number
docs/
  submission-draft.md   Devpost form answers (English) — copy/paste ready
  demo-script.md        3-minute video storyboard + shot list + VO lines
requirements.txt
.env.example
LICENSE  (MIT — required by the hackathon rules: visible at top of repo)
```

## Quick start (local)

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                   # fill the values
uvicorn app.main:app --host 0.0.0.0 --port 8080
# in another terminal, expose it with a public wss URL:
#   ngrok http 8080        →  https://<id>.ngrok.app
#   set PUBLIC_WS_URL=wss://<id>.ngrok.app/ws
```

Twilio Console → Phone Numbers → your number → **Voice Configuration**:
* A call comes in: **Webhook** → `https://<host>/twiml/incoming` (POST)
* Call status changes: leave default.

Then dial the number. With `LANG=en-US` the persona speaks English; set `LANG=ko-KR` for the Korean persona.

### Environment variables (`.env.example`)

| Key | What |
| --- | --- |
| `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN` | Twilio Console → Account Info |
| `TWILIO_PHONE_NUMBER` | Your Twilio number in E.164 (`+1...`) — used to send pact SMS |
| `PUBLIC_WS_URL` | Public `wss://.../ws` URL of this app. **Conversation Relay needs the account upgraded** (trial does not include Conversation Relay — redeem the hackathon promo code). |
| `LANG` | `en-US` (judges) or `ko-KR` (Korean demo) |
| `TTS_PROVIDER`, `TTS_VOICE` | e.g. `Google`, `en-US-Chirp3-HD-Achernar` (default provider = ElevenLabs) |
| `LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL` | Any OpenAI-compatible Chat Completions endpoint (OpenAI, Groq free tier, OpenRouter, Gemini-compatible endpoint…) |
| `DATA_FILE` | Path to the JSON memory store (default `./data/store.json`) |

## Deploy (free)

1. Push this repo to GitHub **public**, MIT `LICENSE` at the root (visible in the About section).
2. Create a free Web Service on Render (or Koyeb / Railway trial) → build `pip install -r requirements.txt` → start `uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
3. Set env vars, copy the `https://…` URL → `PUBLIC_WS_URL=wss://…/ws`, point the Twilio number webhook to `/twiml/incoming`.
   * Render free sleeps after idle — open the app URL once before judging, or use a paid/always-on free tier (Koyeb) so judges reach a live number during Feb 4–16 judging.
4. Dial in from a phone and confirm the full loop: greeting → listen → interrupt → promise → SMS.

## Testing instructions (for judges — paste into Devpost)

1. Call **`<TWILIO NUMBER TO BE FILLED>`** from any phone.
2. The 3 A.M. Senior answers: *"Hey. It's late. Tell me what you were about to send."*
3. Tell him the message you want to send to your ex / your old boss / your 3 a.m. impulse.
4. Let him push back, ask one question at a time, and point out your last promise from an earlier call (call twice to see memory).
5. When you make a promise, he saves it and you receive a **pact SMS** from the Twilio number.
6. No login needed. Available 24/7 until the end of judging (Feb 16, 2027).

## Hackathon requirement checklist

- [ ] Devpost account + Join the hackathon (twilio.devpost.com)
- [ ] Twilio account (free, no credit card) — **phone verification needs the account owner's SMS code**
- [ ] Request the **$25 promo code** (form on the Resources tab; deadline Jan 22 12:00 pm PT; codes start being fulfilled **after Jan 4**; allow 3 business days) — the free trial cannot use Conversation Relay until upgraded
- [ ] Redeem code → Billing → Add funds → Promo code tab → buy a number if needed
- [ ] Deploy + set webhook + `.env`
- [ ] Make a real test call, record it (the rules ask for a live call in the first 10–15 seconds)
- [ ] Public YouTube demo video **< 3 minutes**
- [ ] Public GitHub repo with open-source license visible in About
- [ ] Submit on Devpost: description, repo URL, video URL, phone number, testing instructions, (optional) architecture diagram
- [ ] Pick one track: **Track 2: The Voice-First NPC**

## Sources (rules checked 2026-12-31)

* Hackathon page: https://twilio.devpost.com/ · Rules: https://twilio.devpost.com/rules · Resources: https://twilio.devpost.com/resources
* Conversation Relay: https://www.twilio.com/docs/voice/conversationrelay · WS messages: https://www.twilio.com/docs/voice/conversationrelay/websocket-messages
* TwiML `<ConversationRelay>`: https://www.twilio.com/docs/voice/twiml/connect/conversationrelay

MIT License — see `LICENSE`.
