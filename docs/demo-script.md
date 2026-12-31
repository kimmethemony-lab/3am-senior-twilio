# 3-minute demo video — storyboard & shot list

**Rules that shape this video**
- MUST be **under 3 minutes** — judges are not required to watch past 3:00.
- MUST show the project **working on a real phone call** — the rules' own tip: *"Show a live call working in the first 10 to 15 seconds."*
- MUST be **public on YouTube**; no third-party trademarks or copyrighted music without permission.
- Materials must be in **English** (or have an English translation). VO can be AI text-to-speech (no rule requires the entrant's own voice).
- We are **not** allowed to show third-party brand logos or copyrighted clips; keep the phone screen generic (blur the caller's number).

## Format
- 1920×1080, H.264 MP4, voice-over in English (AI TTS is fine), English on-screen subtitles.
- Screen recordings: phone screen (call on speaker) + laptop terminal showing the server log of the same call (nice proof of tool calls).
- No music, or a self-generated beat only.

## Shot list (target 2:50)

| Time | Visual | Audio / VO |
| --- | --- | --- |
| 0:00–0:07 | Phone lock screen: **02:14**, thumb hovering over the messages app. Cut to the dialer: calling the Twilio number. | VO: "Two fourteen a.m. You already typed the message." |
| 0:07–0:20 | **LIVE CALL — take 1, unedited.** The Senior picks up. Caller (on speaker): *"I'm about to text my ex. I typed 'I miss you'."* Senior: *"Okay. Breath. What's the one fact here — not the story, the fact?"* | Real call audio. No VO over it. |
| 0:20–0:50 | Live call continues: Senior pushes back, one question at a time; caller interrupts midway and the Senior stops, answers what was said. Cut to laptop: the log line `turn: user=... reply=...` appearing as it happens. | Real call audio + VO at 0:40: "That's a live phone call on Twilio Conversation Relay — speech-to-text, the persona, and text-to-speech back to the phone." |
| 0:50–1:15 | Live call: caller makes a promise. The Senior says he'll text it. Phone buzzes: **SMS from the Twilio number** shows on screen: *"Your 3 A.M. pact: 'I won't send it tonight.' Keep it tonight. — Dokyung"* | Real call audio + SMS notification. VO: "The promise isn't just talk. A tool call saves it and Twilio Messages sends it back to the phone." |
| 1:15–1:40 | Second call, same number: hang up and dial again. Senior: *"Back already? Tuesday you promised me you wouldn't send it. What changed?"* | VO over: "He remembers. Every caller's pacts live in a tiny store that gets injected into his memory on the next call." |
| 1:40–2:10 | Animated/static architecture diagram (from README): Phone → Twilio Voice → `<ConversationRelay>` WebSocket → FastAPI → LLM (JSON: reply / save_pact / send_sms) → TwiML/WSS back. Highlight the Twilio parts. | VO: "Here's the stack. Twilio does the voice: speech recognition, turn-taking, TTS. Our FastAPI server speaks Twilio's Conversation Relay WebSocket: setup, prompt, interrupt. Each turn the LLM returns JSON — what to say, whether to save a pact, whether to text it. Tools go through the Twilio Messages API." |
| 2:10–2:30 | Split screen: (a) Korean-language call with the same persona (optional, if recorded), (b) the repo on GitHub showing `LICENSE`, README, `app/main.py`. | VO: "The persona switches language with one env var — English for you, Korean for the demo — and the whole project is MIT-licensed on GitHub." |
| 2:30–2:50 | End card: project name **3 A.M. Senior**, the phone number, "Call it. It's 24/7 until Feb 16", repo URL. | VO: "Everyone has a 2 a.m. message they should never send. Give them someone who picks up instead. It's live — call it." |

## VO script (full, ~300 words, ≈ 2:00 of speech — leaves room for live audio)

> Two a.m. You already typed the message.
> [live call — no VO]
> That's a real phone call. Twilio Conversation Relay is handling the speech recognition, the turn-taking and the voice. Our server is just on the other end of a WebSocket, writing what he says.
> [SMS arrives]
> When you make a promise, a tool call saves it and Twilio Messages sends it back to your phone — a 3 a.m. pact, in his words.
> Call again tomorrow, and he brings it up. He remembers.
> Under the hood: a phone call lands on our Twilio number, which answers with TwiML that connects the call to Conversation Relay. Twilio streams the caller's words to our FastAPI WebSocket — setup, prompt, interrupt. We send text back, Twilio speaks it.
> Each turn the language model returns strict JSON: what he says, whether to save a pact, whether to send the text. Three tools — save a promise, read past promises, text the promise — through the Twilio Messages API.
> One environment variable turns him Korean for our demo; for you he's English.
> Everyone has a 2 a.m. message they should never send. Give them someone who picks up instead.
> He's live right now — call him.

## Recording tips
- Call from a real phone on speaker, screen-record the phone + laptop at the same time (OBS or phone screen capture).
- Do 3–4 takes; pick the one with the best first 15 seconds.
- Blur your own phone number from the phone screen (privacy) — use a generic contact name like "3 A.M. Line".
- Keep the "first 10–15 seconds" a real, unedited live call. This is the single most weighted criterion ("Presentation").
