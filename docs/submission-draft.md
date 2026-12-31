# Devpost submission — copy-paste draft (English)

> Deadline: **Jan 25, 2027, 5:00 PM PT** · Track: **Track 2 — The Voice-First NPC** · Winners: Feb 19, 2027
> Rules say submission materials must be in English (or include an English translation).

## Project name
**3 A.M. Senior — the voice-first NPC who talks you out of texting your ex**

## Elevator pitch (Devpost "tagline", ≤ 200 chars)
> It's 2 a.m. and your thumb is on Send. Call the 3 A.M. Senior: a blunt, warm senior who listens in real time, remembers your last promise, and texts you a pact you can actually keep.

(168 chars)

## Track
Track 2: The Voice-First NPC

## What it does
Call a phone number. A character answers: **Dokyung, the 3 A.M. Senior** — 12 years older than you, has made every mistake you're about to make, dry humor, never shames. You tell him what you were about to send, and to whom. He listens (you can interrupt him mid-sentence), asks one question at a time, strips your message down to the one fact, and pushes back like a real person would. When you make a small promise you can keep tonight ("I won't send it tonight"), he saves it, texts it to you from the Twilio number, and **next time you call he remembers it** — "Didn't you promise me the same thing on Tuesday?"

It's a character people can call back because he remembers them. The persona is inspired by the Korean "선배" (senior mentor) culture — blunt outside, careful inside.

## Inspiration
Most people don't need another self-help list at 2 a.m. They need one person to pick up the phone. We noticed the Track 2 brief asked for a persona "who improvises in the moment, remembers past conversations, and never breaks character" — and built a character whose whole job is that one vulnerable minute.

## How we built it
- **Twilio Programmable Voice + Conversation Relay**: an incoming call hits our FastAPI webhook, which returns `<Connect><ConversationRelay>` pointing at our WebSocket endpoint. Twilio handles speech recognition, text-to-speech, turn-taking and interruption; we bring the brain.
- **WebSocket protocol**: our server reads `setup` / `prompt` (with `last`) / `interrupt` / `dtmf` / `end` messages and streams `text` tokens back to Twilio's TTS.
- **LLM orchestrator with tool calls**: every turn returns strict JSON — `{"reply", "save_pact", "send_sms"}` — so the agent can (1) save a promise into a per-caller store, (2) recall earlier promises into its system prompt as caller memory, and (3) send the caller their **pact SMS** through the Twilio Messages API.
- **Persona prompt engineering**: short spoken turns (~35 words), one question per turn, no lists, no shaming; language-switchable (English for judges, Korean for the demo).
- **Deploy**: FastAPI + uvicorn on a free web host, public HTTPS/WSS URL.

## Challenges we ran into
- `Conversation Relay` is not available on a Twilio free trial account — we had to upgrade with the hackathon promo code before the first real call could go through.
- Keeping phone conversations natural: we tuned the prompt to one-idea-per-turn and handled caller `interrupt` events so stale LLM answers don't talk over the caller.
- Making tool calling deterministic on a voice line: we made the model return JSON with an explicit `save_pact` / `send_sms` decision instead of parsing free-form text.

## Accomplishments that we're proud of
- A working end-to-end live phone call: real phone → Twilio number → Conversation Relay → LLM persona → reply audio → promise saved → SMS received.
- Memory across calls: the second call opens with the previous pact.
- A character that feels like a person, not a support bot — you can interrupt him and he answers what you actually said.

## What we learned
- Voice UX is writing: the same model feels robotic or alive depending on rhythm, turn length and what it refuses to say.
- Twilio Conversation Relay does the hard audio work; the creative surface is the persona + the tools you attach to the phone call.

## What's next
- Multi-language persona (Korean/English auto-switch on the same number).
- Conversation Memory / Conversation Orchestrator integration and a post-call summary for the caller.
- Partner with a youth counselling center to pilot it as a late-night "impulse hotline"; measure calls-that-ended-without-sending.

## Built with
twilio, twilio-conversation-relay, twilio-programmable-voice, twilio-messages-api, python, fastapi, websockets, llm, google-cloud-tts (via Conversation Relay)

## Testing instructions (judges)
1. Call **`+<TWILIO NUMBER — fill before submitting>`** from any phone. No login, free, 24/7 until the end of judging (Feb 16, 2027).
2. The 3 A.M. Senior answers: *"Hey, it's late. Tell me what you were about to send, and to who."*
3. Tell him your 2 a.m. message (e.g. "I want to text my ex 'I miss you'").
4. Let him push back. Interrupt him — he stops and answers.
5. Make a promise ("Okay, I won't send it tonight"). You get a **pact SMS** from the same number.
6. Hang up, call again, and ask "Do you remember me?" — he will bring up your last promise.
7. If the number doesn't answer, the Render free instance may be waking up: wait ~40 seconds and call again.
8. Source: this repository. Video: `<YOUTUBE LINK>`.

## Submission checklist (rules)
- [ ] Public GitHub repo + license visible at top of repo page (About) — `LICENSE` is in the root
- [ ] Public YouTube demo video, **< 3 min**, shows a live call in the first 10–15 seconds
- [ ] Text description (this file)
- [ ] Phone number for judges (or outbound-call trigger)
- [ ] Optional: architecture diagram (see README ASCII diagram; can render as image)
- [ ] Choose **Track 2**
