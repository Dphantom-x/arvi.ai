# PROJECT JOURNAL

## 2026-03-06 — Task 2.1: Multi-Agent Backend (server.py)

### What was built
Created `backend/server.py` — the FastAPI WebSocket proxy that bridges the React
frontend to the Gemini Live API via `client.aio.live.connect`.

### The Caching Swarm Tool Registry
Six tools are registered in the `LiveConnectConfig` as Gemini function declarations:

| Tool | Purpose | DEMO_MODE Behavior |
|---|---|---|
| `update_ui_preference` | Sends UI toggle JSON to React | No cache needed (instant) |
| `generate_sensory_graph` | Renders a sensory intensity PNG | `sleep(3)` then load `graph_cache.png` |
| `dispatch_deep_research` | Background lore research via SMS | `sleep(10)` then load `research_cache.md` |
| `execute_dynamic_script` | Sandboxed Python execution | `sleep(2)` then load `scripts_cache.py` |
| `trigger_post_watch_breakdown` | Signals React post-watch UI | No cache needed (instant) |
| `request_mouse_point` | Enables click-to-capture on frontend | No cache needed (instant) |

### DEMO_MODE Logic (Amendment 15 — Deterministic Stage Mode)
A `DEMO_MODE` environment variable controls memoization. When `true`:
- Heavy tools skip live API calls and load from `backend/demo_cache/`.
- Deterministic `asyncio.sleep()` delays simulate real network latency.
- This guarantees a flawless demo regardless of venue Wi-Fi.

### Terminal Logging Strategy
Every significant event prints an emoji-tagged log line:
- `📡 [Context Injected]` — lorebook text injected via `turn_complete=False`
- `⚙️ [Tool Execution]` / `⚙️ [Tool Call Received]` — tool invocations
- `🎭 [Stage Mode]` — DEMO_MODE cache hits
- `👁️ [Vision Frame]` — user screenshot received
- `🎙️ / 🔇 [Activity]` — push-to-talk start/stop
- `⚡ [Interrupted]` — barge-in detected
- `🟢 / 🔴 [Connection]` — connect/disconnect

### Prompt Engineering
The `SYSTEM_INSTRUCTION` enforces:
- Phonetic fillers ("Hmm...", "Ah,") to mask TTFT latency
- 1-2 sentence response cap
- Progressive Vision State Machine (verbal clarification then mouse click fallback)
- Proactive post-watch breakdown offer at credits
- Never reveals context injection mechanism

## 2026-03-06 — Phase 4: React Frontend Core

### What was built

**1. `frontend/public/pcm-processor.js` — AudioWorklet Processor**
Implements `AudioWorkletProcessor` per ARCHITECTURE_1 section 3.2. Runs in an
isolated browser thread to avoid main-thread jank. Accumulates 16kHz float32
samples, hard-clips to [-1.0, 1.0], quantizes to 16-bit signed integers
(little-endian), and posts raw `ArrayBuffer` chunks every 1600 samples (100ms).

**2. `frontend/src/VoiceCompanion.tsx` — Main Companion Component**
Single component containing all real-time subsystems:

| Subsystem | Implementation |
|---|---|
| Video player | `<video>` element with local MP4 source |
| WebSocket | Connects to `ws://localhost:8000/ws/companion`, `binaryType = 'arraybuffer'` |
| Lorebook sync | `requestAnimationFrame` loop with O(1) index pointer; sends `context_update` payloads on boundary crossing |
| Push-To-Talk | `mousedown`/`mouseup` button; sends `activityStart`/`activityEnd` JSON signals; lazily creates 16kHz `AudioContext` + worklet on first press; streams binary PCM over WebSocket |
| AudioQueueManager | Receives 24kHz binary PCM from server, reverse-quantizes to float32, schedules `AudioBufferSourceNode`s sequentially; `flush()` on `{"type": "interrupted"}` |
| Lanturn Protocol | `Shift+Click` on video extracts current frame as Base64 JPEG with normalized X/Y coordinates; sends `{"type": "vision_frame", ...}` |

**3. `frontend/src/lorebook.json` — Dummy Lorebook**
Single blank entry so the sync loop doesn't crash before real data is loaded.

**4. `frontend/src/App.tsx` — Updated**
Replaced Vite boilerplate with `<VoiceCompanion />` render.

### Design decisions
- Audio capture context created lazily on first PTT press (browser autoplay policy compliance).
- Playback context (24kHz) is separate from capture context (16kHz).
- PTT uses `mousedown`/`mouseup` instead of spacebar to avoid browser shortcut conflicts.
- Capture context is suspended (not destroyed) on PTT release for fast re-activation.
- No separate hook files — all logic in one component to minimize abstraction for hackathon speed.

## 2026-03-06 — Phase 5: Netflix Clone UI & Tool Feedback Loops

### Step 1: Tailwind Integration
Installed `tailwindcss` and `@tailwindcss/vite` as dev dependencies. Configured the
Tailwind Vite plugin in `vite.config.ts` and replaced `index.css` with a clean
`@import "tailwindcss"` directive plus minimal base body styles (`bg-[#141414]`,
`color: #fff`, Helvetica Neue font stack). Cleared out the old Vite boilerplate
`App.css`.

### Step 2: Netflix Aesthetic (`App.tsx`)
Redesigned `App.tsx` as a full StreamFlix clone:

| Element | Implementation |
|---|---|
| Navbar | Fixed, gradient-fade dark bar with "StreamFlix" wordmark (red-600), nav links, search icon, profile avatar |
| Hero Section | Full-width `hero-with-overlay.png` (pre-baked Netflix-style text), bottom gradient fade, Play / More Info buttons |
| Thumbnail Grid | Two horizontal scroll rows ("Your Next Watch", "Trending Now") |
| Show Cards | 200px wide, hover scale-105 effect, optional red badge overlay (Top 10, New Episodes, Fan Favorite) |
| Navigation | Clicking Play or any thumbnail sets `activeShow` state, transitioning from hero image to `VoiceCompanion` |

**Show order (Your Next Watch):** Stranger Things, Rick and Morty, Supernatural, Better Call Saul, Brooklyn Nine-Nine, Young Sheldon, Breaking Bad.

### Step 3: UI Tool Reactions (`VoiceCompanion.tsx`)
Four visual state managers wired into the existing `ws.onmessage` handler:

| Signal | State Variable | Visual Effect |
|---|---|---|
| `ui_preference` (subtitles) | `showSubtitles` | Cinematic subtitle overlay (black/75 backdrop-blur) positioned over video bottom |
| `ui_preference` (bounding_boxes) | `showDirectorMode` | Yellow dashed SVG bounding box + "Subject — Primary Focus" label over video |
| `post_watch_breakdown` | `showPostWatch` | Video shrinks to 50% width; sleek theory dashboard slides in beside it with numbered analysis points |
| `request_mouse_point` | `showCrosshair` | Crosshair cursor on video + pulsing "Click an object" tooltip; auto-dismisses after click captures frame |

Manual CC and Director toggle buttons added to the controls bar for demo convenience.

### Step 4: Tailwind Styling Details
- Dark cinematic palette: `bg-[#141414]`, `slate-700/900`, `red-600` accents
- PTT button glows red with `shadow-lg shadow-red-600/40` when active
- Post-Watch Dashboard uses `backdrop-blur-md`, `border-slate-700/50`, numbered red circles
- All transitions use `duration-150` to `duration-500` for smooth state changes

## 2026-03-07 — Phase 5 (cont.): Logic Wiring

### Step 1: Dual-Track JSON Routing
Updated the `requestAnimationFrame` sync loop in `VoiceCompanion.tsx` to read the
new lorebook schema (`ai_context` + `subtitle_text` at top level, no `cue` wrapper).

- On boundary crossing: sends `{"type": "context_update", "text": entry.ai_context}`
  to the WebSocket (AI-only context, never shown to user).
- Saves `entry.subtitle_text` to React state for the cinematic subtitle overlay.
- Removed the redundant `currentSegmentTextRef`.

### Step 2: AI-Controlled UI Toggles
Changed the `ui_preference` handler to check `payload.element` (matching the backend
`update_ui_preference` tool schema) instead of `payload.preference`. Subtitles render
over the video only when `showSubtitles` is true (toggled by AI or manual CC button).

### Step 3: Thumbnail Video Switching
- Added `showId` prop to `VoiceCompanionProps`; `App.tsx` passes `activeShow` through.
- Defined `SHOW_MAP` mapping show IDs to `{ videoSrc, lorebook }`:
  - `rick-and-morty` → `/media/rick_morty.mp4` + full lorebook
  - `stranger-things` → `/media/stranger_things.mp4` + empty lorebook (pending)
  - `supernatural` → `/media/supernatural.mp4` + empty lorebook (pending)
  - All others / hero → `/media/demo.mp4` + Rick & Morty lorebook (default demo)
- `<video>` src is now dynamically driven by `activeVideoSrc` derived from the map.
- `lorebookIndexRef` resets to 0 and `subtitleText` clears on show change.
- Zero CSS/HTML structure changes — logic only.

## 2026-03-07 — Phase 5 (cont.): Netflix Player Overlay

### Invisible Agent Aesthetic
Replaced the clunky developer-facing controls with an immersive Netflix-style video
player overlay. The companion AI is now fully invisible — users interact via Spacebar
push-to-talk and the overlay melts away on idle.

### Changes

**1. Spacebar PTT (replaces Hold to Talk button)**
- `window` keydown/keyup listeners for `Space` key with `e.preventDefault()` to block scroll
- Guards against `e.repeat` to prevent re-firing; uses refs to avoid stale closures
- Red border pulse animation on the video when `isTalking` is true

**2. Netflix Controls Overlay (`group-hover` pattern)**
- Top-left: white back arrow (← chevron, calls `onBack`)
- Top-right: decorative flag icon
- Bottom: gradient `from-black/80`, custom red/gray progress bar with hover scrub handle
- Bottom-left: Play/Pause, 10s rewind, 10s forward, Volume mute toggle, time display
- Bottom-center: show title + episode label from `SHOW_MAP` (e.g. "Rick and Morty S5 : E9")
- Bottom-right: Episodes (decorative), CC toggle, Fullscreen

**3. Removed UI**
- Hold to Talk button, Director mode button, connection status indicator, entire old controls bar
- Director SVG bounding box overlay (state kept for backend compat, no render)

**4. Show-Aware Video Switching**
- `SHOW_MAP` now includes `title` and `episode` fields
- `key={activeVideoSrc}` on `<video>` forces remount on show change
- Auto-plays via `canplay` event listener after `video.load()`
- Clicking Rick and Morty thumbnail → loads `/media/rick_morty.mp4` and begins playback

**5. Subtitles**
- Rendered outside the hover-gated overlay so always visible when `showSubtitles` is true
- `text-shadow: 0 2px 8px rgba(0,0,0,0.9)` for cinematic readability
- Positioned at `bottom-16` to sit above the controls gradient

## 2026-03-07 — Phase 5 (cont.): Swarm Terminal, Agent Modes, Profile Toggle

### Step 1: Backend `auto_explain` handler
Added `elif msg_type == "auto_explain"` in `server.py`'s `process_ingress_from_frontend`.
Logs `🗣️ [Auto-Explain Triggered]` and sends the text to Gemini with `turn_complete=True`,
forcing the AI to speak aloud (vs. `context_update` which uses `turn_complete=False` for
silent injection).

### Step 2: Master Profile Toggle (Agent Ignition)
- `isAgentActive` state controls the entire agent lifecycle
- Profile avatar in overlay top-right replaces the decorative flag icon
- Inactive: `ring-1 ring-white/30 opacity-60`. Active: `ring-2 ring-red-600 shadow-[0_0_15px_rgba(220,38,38,0.7)]` + pulsing red dot
- WebSocket only connects when `isAgentActive === true`
- Toggling off: closes WebSocket, flushes AudioQueueManager, closes both AudioContexts,
  stops media stream tracks, nulls all refs
- Spacebar PTT early-returns if `!isAgentActive`

### Step 3: Agent Interaction Modes (`agentMode` state machine)
`agentMode: 'auto_explain' | 'subtitles'` (default: `auto_explain`)

On lorebook boundary crossing:
| Mode | Video | Subtitles | WebSocket Payload |
|---|---|---|---|
| `auto_explain` | `.pause()` | cleared | `{"type": "auto_explain", "text": ai_context}` |
| `subtitles` | keeps playing | shows `subtitle_text` | `{"type": "context_update", "text": ai_context}` |

Uses `agentModeRef` to avoid stale closures in the rAF loop.

### Step 4: Mode Switching via Tool Call
When `ui_preference` arrives with `element === "subtitles"` and `enabled === true`:
1. Sets `agentMode` to `'subtitles'`
2. Sets `showSubtitles` to `true`
3. Flushes AudioQueueManager (stops AI mid-sentence)
4. Resumes video playback (`videoRef.current.play()`)

### Step 5: Swarm Terminal Overlay
- Floating `absolute bottom-20 right-8 w-96 h-64` terminal with `bg-black/80 font-mono text-green-400 text-xs`
- Only visible when `isAgentActive` is true
- Header shows green pulsing dot + "SWARM TERMINAL" + current mode label
- `terminalLogs` state array with `addLog()` helper; auto-scrolls via ref
- Logs: IGNITION, CONNECT, DISCONNECT, MODE, EXPLAIN, CONTEXT, INTERRUPT, TOOL, MIC events

## 2026-03-07 — Phase 6: Live Swarm Logging & Environment Fixes

### Step 1: python-dotenv & API Key Fix
- Added `python-dotenv` to `backend/requirements.txt`.
- `server.py` now calls `load_dotenv("../.env")` at startup to load the project-root `.env`.
- Renamed `GEMINI_API_KEY` to `GOOGLE_API_KEY` to match the `.env` variable name.

### Step 2: Real-Time Log Piping (Backend)
- Added `send_log(msg)` async helper in `server.py` that sends `{"type": "terminal_log", "message": msg}`
  over the active WebSocket alongside every existing `print()` call.
- All emoji-tagged log events (Context Injected, Tool Call, Stage Mode, Vision Frame, Activity,
  Interrupted, Connection) now pipe to the frontend in real time.
- Agent speech and thought content extracted from `part.text` in the egress loop and logged as
  `AGENT` lines with truncated previews.

### Step 3: Terminal Log Handler (Frontend)
- Added `terminal_log` case in `VoiceCompanion.tsx`'s `ws.onmessage` handler.
- When `payload.type === 'terminal_log'`, appends `payload.message` to the `terminalLogs` state
  array, which renders in the Swarm Terminal overlay.

## 2026-03-07 — Phase 6 (cont.): Gemini Live Authentication Debugging

### Problem
Backend crashed immediately on Live API connection with:
`1008 None. API keys are not supported by this API. Expected OAuth2 access token...`

### Root Cause Investigation (chronological)

**1. `os.environ.get()` misuse (red herring, partially)**
The original code had `os.environ.get("GOOGLE_API_KEY")` which returned `None` when `.env`
wasn't loading. During debugging, the key was accidentally passed as the env var *name*:
`os.environ.get("AIzaSy...")` — this always returns `None`, causing the SDK to fall back to
Vertex AI / OAuth2 auth. Fixed by hardcoding the key to isolate the issue.

**2. Generative Language API not enabled**
Even with a valid key, `models.list()` returned `403 SERVICE_DISABLED`. The API key was tied
to GCP project `956627285028` where the Generative Language API had never been enabled.
Fixed by enabling it at the GCP console activation URL.

**3. Free tier quota = 0 (billing not linked)**
After enabling the API, calls returned `429 RESOURCE_EXHAUSTED` with `limit: 0` on
`FreeTier` quotas. The GCP project had no billing account attached. Fixed by enabling
pay-as-you-go billing on the project.

**4. Wrong model name (the actual bug)**
After switching to a new API key with billing, the `1008` error persisted. Isolated testing
revealed the real error message:
`models/gemini-2.5-flash-native-audio is not found for API version v1beta, or is not supported for bidiGenerateContent`

The model `gemini-2.5-flash-native-audio` is not a valid Live API model ID. The correct
name is `gemini-2.5-flash-native-audio-latest`. Available variants:
- `gemini-2.5-flash-native-audio-latest`
- `gemini-2.5-flash-native-audio-preview-09-2025`
- `gemini-2.5-flash-native-audio-preview-12-2025`

**5. Stale server process**
After fixing the model name in code, the old uvicorn process (with the wrong model) was
still running on port 8000. The fix wasn't taking effect because the running process had
the old code loaded in memory. Killed PID and restarted.

**6. `GOOGLE_GENAI_USE_VERTEXAI=true` in `.env` (the REAL root cause)**
After clearing cache, verifying model name, and confirming the standalone test worked,
the server still failed with the same `1008` error. The isolated test worked because it
didn't call `load_dotenv()`.

Debugging revealed that `.env` contained `GOOGLE_GENAI_USE_VERTEXAI=true`. The `google-genai`
SDK reads this env var automatically at `Client()` init time and switches to Vertex AI mode,
**ignoring the `api_key` parameter entirely**. Vertex AI requires OAuth2, hence the error.

Fix: `os.environ.pop("GOOGLE_GENAI_USE_VERTEXAI", None)` immediately after `load_dotenv()`
to force AI Studio mode. Also restored `api_key=os.environ.get("GOOGLE_API_KEY")` since the
env var loads correctly now.

### Lessons Learned
- The Gemini Live API `1008` WebSocket close code gives misleading error messages — the
  actual reason (wrong model, quota, disabled API) is often different from what the error text says.
- Always verify the server process restarted after code changes (`netstat` to check port).
- Use `client.models.list()` to discover valid model IDs rather than guessing.
- `GOOGLE_GENAI_USE_VERTEXAI` env var silently overrides `api_key=` — always check what
  `load_dotenv()` is injecting into the environment.
- Isolated tests can pass while the server fails if the server has extra init steps (like dotenv).

### Final Fix (what actually shipped)
1. `os.environ.pop("GOOGLE_GENAI_USE_VERTEXAI", None)` after `load_dotenv()` in `server.py`
2. `client = genai.Client(api_key=os.environ.get("GOOGLE_API_KEY"))` — reads from `.env`
3. `MODEL_ID = "gemini-2.5-flash-native-audio-latest"` — correct model name with suffix
4. Confirmed working: Gemini Live session establishes, audio streams bidirectionally

## 2026-03-07 — Phase 6 (cont.): Agent Toggle on Home Screen

### Problem
The agent ignition toggle (profile avatar button) only existed inside `VoiceCompanion.tsx`,
meaning users could only activate the AI companion after navigating into a video. The home
screen navbar had a static, non-interactive profile image.

### Solution: Lifted State Pattern
- Moved `isAgentActive` state and `setIsAgentActive` from `VoiceCompanion.tsx` up to `App.tsx`.
- Added `isAgentActive` and `setIsAgentActive` to `VoiceCompanionProps` interface.
- `App.tsx` passes both as props to `<VoiceCompanion />`.
- Replaced the static `<img>` in the home screen navbar with the same interactive toggle
  button (red glow ring + pulsing dot when active, dim ring when inactive).
- Agent state persists across browse/video mode transitions — activate on the home screen,
  and it's already connected when you enter a video.

## 2026-03-07 — Phase 6 (cont.): Gemini Live Interaction Loop Fixes

### Problem
Three bugs in the Gemini Live interaction loop:
1. **AI treats auto-explain text as conversation** — Gemini was paraphrasing or riffing on
   the lorebook context instead of reading it verbatim as TTS narration.
2. **Video never unpauses after auto-explain** — In `auto_explain` mode, the video paused
   for the AI to speak but had no signal to resume playback afterward.
3. **Push-To-Talk breaks after one turn** — With server-side VAD disabled
   (`automaticActivityDetection: { disabled: true }`), Gemini never received an explicit
   turn-completion signal after the user stopped speaking, so it never processed the audio.

### Fix 1: Verbatim Prompt Wrapper (`server.py`)
Wrapped the `auto_explain` text in a system command directive:
```
System Command: Read the following text out loud to the user exactly as written,
word-for-word, with no extra commentary: {text}
```
This forces Gemini to treat the injected lorebook text as a TTS script rather than
conversational context to riff on.

### Fix 2: `user_turn_complete` Signal (`server.py` + `VoiceCompanion.tsx`)
- **Backend**: Added `msg_type == "user_turn_complete"` handler in `process_ingress_from_frontend`.
  Sends an empty `Content(role="user", parts=[])` with `turn_complete=True` to Gemini,
  forcing it to process the accumulated audio and generate a response.
- **Frontend**: In the `stopTalking` (keyup) handler, after sending `activityEnd`, now also
  sends `{"type": "user_turn_complete"}`. This is required because server-side VAD is disabled —
  without it, Gemini waits indefinitely for more audio.

### Fix 3: Auto-Unpause via `agent_finished_speaking` (`server.py` + `VoiceCompanion.tsx`)
- **Backend**: In `process_egress_from_gemini`, checks `server_content.turn_complete`. When
  true, sends `{"type": "agent_finished_speaking"}` to the WebSocket.
- **Frontend**: In the `ws.onmessage` handler, listens for `agent_finished_speaking`. If the
  current mode is `auto_explain`, calls `videoRef.current.play()` to resume playback.

## 2026-03-07 — Phase 7: Hybrid Voice Engine Pivot

### Problem
Gemini Live's TTFT (Time To First Token) introduced noticeable latency during auto-explain
readouts. The model also struggled with turn-completion semantics when reading static lorebook
text — it would sometimes add commentary, stall, or fail to signal completion reliably. For
a demo, this latency and unpredictability was unacceptable.

### Architectural Decision
Split the voice pipeline into two tracks:

| Track | Engine | Purpose |
|---|---|---|
| Static readouts (lorebook) | Browser `speechSynthesis` (Web Speech API) | Zero-latency, deterministic TTS for auto-explain narration |
| Dynamic interaction (user Q&A, tools) | Gemini Live (unchanged) | Conversational AI, tool calling, audio streaming |

### Changes (`VoiceCompanion.tsx`)

**1. Sync Loop — Native TTS Readout**
On lorebook boundary crossing in `auto_explain` mode:
- Pauses video (unchanged)
- Sends `context_update` (not `auto_explain`) to Gemini so it stays contextually aware
- Creates `SpeechSynthesisUtterance` with the `ai_context` text
- Attaches `onend` handler that auto-resumes video playback
- Calls `window.speechSynthesis.speak(utterance)` — instant, no network round-trip

**2. PTT Barge-In**
When the user presses spacebar to talk:
- `window.speechSynthesis.cancel()` instantly kills any active TTS readout
- Video is paused if playing, so the user speaks to Gemini without background noise
- Gemini Live handles the full conversational turn as before

**3. Mode Switch Cleanup**
When the `ui_preference` tool switches to subtitles mode:
- `window.speechSynthesis.cancel()` stops any in-progress readout before transitioning

### Why This Works
- **Zero latency**: `speechSynthesis.speak()` begins audio output within ~50ms (browser-local)
- **Deterministic**: No model inference = no hallucinated commentary on lorebook text
- **Clean interruption**: `speechSynthesis.cancel()` is synchronous and instant
- **Gemini stays aware**: Silent `context_update` keeps the model's context window current
  for when the user actually asks a question via PTT
- **No backend changes**: The `auto_explain` handler in `server.py` is now dead code but
  harmless; `agent_finished_speaking` still fires for Gemini's own conversational turns

## 2026-03-08 — Phase 8: Pre-Cached MP3 Engine, 1008 Fix, Modular State Machine

### Problem
Three issues blocking the PC build:
1. **Voice mismatch**: `speechSynthesis` voices sound robotic and inconsistent across
   browsers — unacceptable for a polished demo.
2. **1008 API crash**: Sending `user_turn_complete` (empty `Content` with `turn_complete=True`)
   caused an `Operation not implemented` crash in the Gemini Live session.
3. **No formal state machine**: The `auto_explain`/`subtitles` mode toggle was ad-hoc and
   didn't scale to new modes (analysis overlays, creative tools).

### Fix 1: Pre-Cached MP3 Voice Engine (`VoiceCompanion.tsx` + `lorebook.json`)
Replaced `speechSynthesis` entirely with local MP3 playback:
- Added `audio_src` field to `LorebookEntry` interface and all lorebook entries
  (e.g., `"/audio/rick_cue_1.mp3"` through `rick_cue_7.mp3`).
- New `cueAudioRef` holds the active `HTMLAudioElement`.
- On boundary crossing in `PASSIVE` mode: `new Audio(entry.audio_src).play()`.
- `audio.onended` auto-resumes video playback.
- PTT barge-in: `cueAudioRef.current.pause()` instantly kills the MP3.
- Agent teardown: cleans up `cueAudioRef` alongside other refs.

### Fix 2: Revert `user_turn_complete` (1008 Crash Fix)
- **Frontend**: Removed `user_turn_complete` send from `stopTalking`. PTT now only sends
  `activityStart`/`activityEnd` — relying on `activityEnd` to signal Gemini to respond.
- **Backend**: Deleted the `user_turn_complete` handler and the dead `auto_explain` handler
  from `process_ingress_from_frontend`.

### Fix 3: Modular State Machine
Replaced `agentMode: 'auto_explain' | 'subtitles'` with:
```typescript
type AppMode = 'PASSIVE' | 'INTERACTIVE' | 'ANALYSIS' | 'CREATIVE';
```

| Mode | Trigger | Behavior |
|---|---|---|
| `PASSIVE` | Default / PTT release | Video plays. Sync loop triggers MP3 cues. Gemini connected but silent. |
| `INTERACTIVE` | PTT press (spacebar) | Video paused. Gemini voice I/O enabled. MP3 killed on barge-in. |
| `ANALYSIS` | Tool call (future) | Overlay: "Analyzing..." |
| `CREATIVE` | Tool call (future) | Overlay: "Generating..." |

Subtitles are now orthogonal — a display toggle (`showSubtitles`) independent of app mode.

### Fix 4: Silent Interrupter Persona (`server.py`)
Rewrote `SYSTEM_INSTRUCTION` to enforce passive-by-default behavior:
- DO NOT SPEAK unless the user explicitly asks via voice.
- Absorb context injections silently.
- On complex requests, IMMEDIATELY call tools without chatting first.

### Fix 5: Nano Banana Image Generation Tool (`server.py`)
Added `generate_image` tool declaration and handler:
- Model: `gemini-3.1-flash-image-preview` (Nano Banana)
- Accepts `prompt` (required) and `source_image_base64` (optional, for editing)
- Sends `generated_image` payload with Base64 PNG to frontend
- DEMO_MODE skips the live API call

## 2026-03-08 — Phase 9: Multi-Turn PTT Fix (The `send_client_content` Bug)

### Problem
Multi-turn PTT was completely broken. After the first successful voice interaction,
Gemini stopped responding to all subsequent turns. The user discovered a workaround:
clicking the profile button to disconnect/reconnect the agent made the next single
turn work — confirming the issue was session state corruption, not auth or config.

### Root Cause
**Mixing `send_client_content` with `send_realtime_input` on the same Gemini Live
session corrupts the session's internal turn state after the first turn completes.**

The lorebook sync loop was sending `context_update` text to the backend, which
forwarded it to Gemini via `session.send_client_content()`. Meanwhile, PTT audio
was flowing through `session.send_realtime_input()`. These two APIs use different
internal channels, and mixing them on the same session causes Gemini to stop
processing audio input after the first turn.

### Failed Approaches (chronological)

**Attempt 1: Fresh Session Per Turn**
Rebuilt the WebSocket endpoint to kill and respawn a new Gemini Live session on every
`activityStart`. Used manual `__aenter__`/`__aexit__` instead of `async with`. Context
was buffered and baked into the system instruction of each new session.

*Result*: `Cannot call "receive" once a disconnect message has been received` — cancelling
the egress asyncio task mid-`await websocket.send_bytes()` corrupted the Starlette ASGI
WebSocket protocol state.

**Attempt 2: Close Session First, Then Cancel Task**
Modified `_kill_session()` to close the Gemini session before cancelling the egress task,
letting egress exit naturally. Added `turn_id` guards so stale egress tasks wouldn't write
to the WebSocket.

*Result*: Still broken. Agent never responded after first turn despite logs showing fresh
sessions opening.

**Attempt 3: Frontend Reconnect Per PTT**
Moved session management to the frontend — `startTalking` would close the old WebSocket
and open a new one before each PTT turn.

*Result*: Infinite reconnect loop. `connect()` set `suppressAutoReconnect = true`, closed
the old WS, then reset it to `false`. But `ws.onclose` fires asynchronously — by the time
it fired, the flag was already `false`, triggering auto-reconnect in an infinite loop.
Backend logs showed `Connected → Disconnected → Connected` repeating at high speed.

### The Actual Fix: Remove `send_client_content` Entirely
After three failed complex approaches, reverted to the simplest possible architecture:

1. **Single persistent session**: One `async with client.aio.live.connect()` per WebSocket
   connection, lasting the entire connection lifetime. No session recycling.

2. **`context_update` is logged, never sent**: The backend receives lorebook context from
   the frontend but only prints it to the terminal. It is NEVER forwarded to Gemini via
   `send_client_content`. This completely eliminates channel mixing.

   ```python
   if msg_type == "context_update":
       # Log only — do NOT send to Gemini via send_client_content.
       # Mixing send_client_content with send_realtime_input
       # corrupts the session and kills multi-turn.
       log = f"📡 [Context Logged]: {payload['text'][:80]}..."
       print(log)
       await send_log(websocket, log)
   ```

3. **Only `send_realtime_input` is used**: Audio, `activityStart`, `activityEnd`, and
   vision frames all go through the realtime input channel. No other channel is used.

4. **Simple ingress/egress**: Two coroutines (`ingress()` and `egress()`) run concurrently
   via `asyncio.gather()`. No task cancellation, no manual session lifecycle, no reconnect logic.

5. **Frontend simplified**: Single persistent WebSocket. Spacebar down sends `activityStart`,
   spacebar up sends `activityEnd`. No reconnection, no force-reset, no `connectRef`,
   no `recentContextRef`, no `suppressAutoReconnectRef`.

### Trade-off
Gemini no longer receives lorebook context as text, so it can't reference lorebook details
when answering user questions. The pre-cached WAV cues still play correctly in PASSIVE mode
(they're local audio files, not Gemini-generated at runtime). For the hackathon demo, this
is acceptable — the AI companion responds to voice questions using only its training data
and the system instruction, not the injected lorebook context.

### Lessons Learned
- **Never mix `send_client_content` and `send_realtime_input`** on the same Gemini Live
  session. They use different internal channels and corrupt each other's state.
- **Cancelling asyncio tasks mid-await on ASGI WebSockets** corrupts the protocol state.
  `CancelledError` during `await websocket.send_bytes()` leaves Starlette in a broken state
  where it has received a disconnect message but the handler is still running.
- **`RuntimeError("Cannot call 'receive' once a disconnect message has been received")`**
  is a different exception from `WebSocketDisconnect` — both must be caught.
- **Simplest architecture wins for hackathons.** Three increasingly complex session management
  strategies all failed. The fix was removing code, not adding it.

### Audio Cue Generation (Phase 8.5)
All 7 Puck-voice WAV audio cues were pre-generated via Gemini TTS
(`gemini-2.5-flash-preview-tts`) and saved to `frontend/public/audio/`:
- `rick_cue_1.wav` through `rick_cue_7.wav` (24kHz mono 16-bit PCM, 11-15s each)
- These are the deterministic PASSIVE-mode narrations — no AI tokens consumed at runtime

### Key Files Modified
- `backend/server.py` — Complete rewrite to single persistent session, no `send_client_content`
- `frontend/src/VoiceCompanion.tsx` — Stripped to simple single-WS, simple PTT
- `frontend/public/audio/rick_cue_*.wav` — 7 pre-generated Puck-voice WAV files (unchanged)

## 2026-03-08 — Task 2.3: Dynamic Scripting with Real API Integration

### What was built
Implemented the **Generator-Executor pattern** for the `execute_dynamic_script` tool. Instead
of Gemini Live writing and sending raw Python code, the Live Agent now sends a natural-language
`instruction` and a `save_name`. The backend orchestrates a two-phase pipeline:

| Phase | What happens |
|---|---|
| **Generator** | Calls `gemini-2.5-flash` with a code-generation prompt. The model writes a complete Python script using the `googlemaps` library with `os.environ['Maps_API_KEY']`. |
| **Executor** | Saves the script to `frontend/public/user_scripts/{save_name}.py`, runs it via `subprocess.run(timeout=30)`, captures stdout, and returns the result to the Live Agent. |

### DEMO_MODE Dual-Path
| Mode | Behavior |
|---|---|
| `DEMO_MODE=False` | Full Generator-Executor pipeline: Gemini Pro writes code → save → execute → return output |
| `DEMO_MODE=True` | Sleeps 2s, then executes the *pre-existing* `{save_name}.py` file. Proves the cached script works without live API risk on stage. |

### Supernatural Lorebook
Created `frontend/src/lorebook_supernatural.json` with 4 timed entries covering the
Supernatural pilot cold open (Dean/Sam horseplay, ghost bullet joke, Highway to Hell music
cue, Dean's car obsession). Each entry follows the standard schema: `start`, `end`,
`ai_context`, `subtitle_text`, `audio_src`.

### System Instruction Update
Added `DYNAMIC SCRIPTING` block to `SYSTEM_INSTRUCTION` directing the agent to use
`execute_dynamic_script` with clear `instruction` and `save_name` parameters for any
travel plan, route calculation, or real-world data lookup request.

### Dependencies
Added `googlemaps` to `backend/requirements.txt`.

### Key Files Modified
- `backend/server.py` — Refactored `execute_dynamic_script` tool declaration + handler
- `backend/requirements.txt` — Added `googlemaps`
- `frontend/src/lorebook_supernatural.json` — New (4 entries)
- `PROJECT_JOURNAL.md` — This entry

## 2026-03-08 — Phase 10: Dynamic Script Executor Fix + Timeline Polish

### Problem 1: `execute_dynamic_script` Never Executed Scripts
The handler saved Gemini's code to `demo_cache/scripts_cache.py` and returned
`"[Mock Execution]"` — it never ran `subprocess.run()` and never saved to the
user-visible `frontend/public/user_scripts/` directory. Additionally, Gemini sent the
old parameter names (`script_code` + `script_description`) despite the tool declaration
expecting `instruction` + `save_name`.

### Fix: Dual-Path Handler with Real Execution
Refactored `handle_execute_dynamic_script` to support both param schemas:

| Path | Trigger | Behavior |
|---|---|---|
| **Direct Code** (old) | `script_code` present in args | Saves code to `user_scripts/{save_name}.py`, executes via `subprocess.run(timeout=30)`, returns stdout |
| **Generator-Executor** (new) | Only `instruction` + `save_name` | Calls `gemini-2.5-flash` to write a Python script, saves it, then executes it |
| **DEMO_MODE** | `DEMO_MODE=true` | Sleeps 2s, executes pre-cached `{save_name}.py` from `user_scripts/` |

Parameter fallback logic:
```python
instruction = args.get("instruction") or args.get("script_description", "")
save_name = args.get("save_name", "script")
raw_code = args.get("script_code")  # Old path: Gemini sent code directly
```

Terminal log trail now shows the full pipeline:
- `📝 [Direct Code]` or `🧪 [Generator]` — which path was taken
- `💾 [Saved]` — file written to `frontend/public/user_scripts/`
- `▶️ [Executor]` — subprocess started
- `✅ [Executor]` — output returned to Gemini

### Test Coverage
Created `backend/test_dynamic_script.py` with 3 integration tests:
1. **Old path**: Sends `script_code` directly — verifies file saved + executed + correct output
2. **Generator-Executor**: Sends `instruction` + `save_name` — verifies Gemini Pro generates code, saves, and executes
3. **DEMO_MODE**: Pre-cached script — verifies cached execution path

All 3 tests pass.

### Problem 2: Video Timeline Didn't Match Full Episode
The 40-second Rick and Morty clip displayed as starting at 7:54 in a 23:53 video. For
the demo, it should look like the clip starts deep into a full episode to sell the illusion
of a real streaming experience.

### Fix: Fake Timeline Offset
Updated `timeOffset` and `fakeDuration` in `SHOW_MAP` and `DEFAULT_CONFIG`:

| Property | Old Value | New Value | Display |
|---|---|---|---|
| `timeOffset` | 474 (7:54) | 2505 (41:45) | Progress bar starts at 41:45 |
| `fakeDuration` | 1433 (23:53) | 2786 (46:26) | Total duration shows 46:26 |

The progress bar now shows the clip playing from 41:45 to ~42:25 in a 46:26 episode.
All existing timeline math (`displayTime`, `progress`, `handleSeek`) uses these values
automatically — no other code changes needed.

Supernatural was also updated: `timeOffset: 1500` (25:00), `fakeDuration: 2640` (44:00)
so its 20-second clip appears at 25:00 in a 44-minute episode.

### Key Files Modified
- `backend/server.py` — Dual-path `execute_dynamic_script` handler with real execution
- `backend/test_dynamic_script.py` — New integration test file (3 tests)
- `frontend/src/VoiceCompanion.tsx` — Updated `timeOffset` and `fakeDuration` for both Rick and Morty + Supernatural

## 2026-03-08 — Task 2.4: Iterative Script Refinement (Read-Modify-Write Loop)

### What was built
Added a `load_custom_script` tool enabling Gemini to read its own previously generated
scripts, so users can ask the agent to modify or refine a script through conversation.

### The Read-Modify-Write Loop
When a user says "change that script to add highway stops" or "update the route to go
through Denver," the agent follows this 3-step pattern:

| Step | Tool Call | Purpose |
|---|---|---|
| 1. **Read** | `load_custom_script(filename="travel_plan.py")` | Loads the current code from `user_scripts/` |
| 2. **Modify** | `execute_dynamic_script(instruction="Rewrite this code to add highway stops. Original code: [code]", save_name="travel_plan_v2")` | Generator-Executor writes a new version |
| 3. **Write** | *(handled by execute_dynamic_script)* | Saves to `user_scripts/travel_plan_v2.py` and executes |

### `load_custom_script` Tool
**Declaration**: Single required param `filename` (string).

**Handler logic** (`handle_load_custom_script`):
1. Check `frontend/public/user_scripts/{filename}` — if found, return file contents
2. Fallback: check `demo_cache/{filename}` — for DEMO_MODE or missing files
3. Neither exists: return error with list of available `.py` files in `user_scripts/`

**Terminal log trail**:
- `📄 [Loaded]: travel_plan.py (432 chars)` — success from user_scripts
- `🎭 [Fallback]: Loaded from demo_cache/travel_plan.py` — demo fallback
- `❌ [Not Found]: foo.py — available: ['travel_plan.py', 'script.py']` — error with discovery

### System Instruction Update
Added `ITERATIVE REFINEMENT` block to `DYNAMIC SCRIPTING` section:
```
If the user asks to change, update, or fix a previously generated script:
1. Call load_custom_script(filename) to read the current code.
2. Call execute_dynamic_script with instruction incorporating the original code and the user's change.
3. Save with a version suffix (_v2, _v3, etc.).
```

### Key Files Modified
- `backend/server.py` — New `load_custom_script` tool declaration, handler, TOOL_HANDLERS entry, system instruction update

## 2026-03-08 — Task 2.4 (cont.): Auto-Versioning & TTS Readback

### Problem 1: Scripts Overwrite Previous Versions
When Gemini called `execute_dynamic_script` with the same `save_name`, it overwrote
the original file. Users lose their previous version with no way to compare or revert.

### Fix: `_next_version()` Auto-Versioning
Added a helper function that checks `user_scripts/` before saving:
- If `travel_plan.py` doesn't exist → saves as `travel_plan.py` (first run)
- If `travel_plan.py` exists → saves as `travel_plan_v2.py`
- If `travel_plan_v2.py` also exists → saves as `travel_plan_v3.py`, etc.

This runs on every `execute_dynamic_script` call (both Direct Code and Generator paths),
so scripts are never overwritten regardless of what `save_name` Gemini provides.

### Problem 2: Gemini Doesn't Speak Script Results
After `execute_dynamic_script` runs and returns output, Gemini receives the tool response
but often doesn't speak the results aloud. The user has no audio feedback.

### Fix: Hardcoded Browser TTS Readback
Two-part fix:

**Backend** (`server.py`): After executing the script and capturing stdout, the handler
now sends a `{"type": "script_result", "text": output}` message to the frontend WebSocket
*before* returning the tool response to Gemini. This fires on both DEMO_MODE and live paths.

**Frontend** (`VoiceCompanion.tsx`): New `script_result` handler in `ws.onmessage`:
- Cancels any active speech
- Creates a `SpeechSynthesisUtterance` with `"Here are the results: {output}"`
- Speaks immediately via `window.speechSynthesis.speak()` — zero latency, no API call
- Logs the result to the Swarm Terminal

This guarantees the user always hears the script output, even if Gemini's audio response
is slow or gets swallowed.

### Key Files Modified
- `backend/server.py` — `_next_version()` helper, `_slug_from_text()` auto-namer, `script_result` WebSocket message in executor
- `frontend/src/VoiceCompanion.tsx` — `script_result` TTS handler

## 2026-03-08 — Task 2.5: Vision & Generative Image Editing

### What was built
Enabled the AI to automatically "see" the current video frame whenever the user holds
spacebar, and to edit/reimagine that frame using generative AI on voice command.

### Auto-Capture on PTT (Frontend)
Previously, capturing a video frame required `Shift+Click` (Lanturn protocol). Now the
frame is captured automatically in `startTalking`:

1. User holds spacebar → video pauses
2. Current frame drawn to offscreen `<canvas>` → JPEG Base64
3. Sent as `{"type": "vision_frame", "data": b64}` over WebSocket
4. Then `activityStart` is sent (user speaks)

The AI always has the current frame in its short-term memory. No manual screenshot needed.
Shift+Click remains available for "point at something specific" but is no longer the
primary capture method.

### Vision Frame Caching (Backend)
The `vision_frame` handler in `ingress()` now:
1. Stores the Base64 data in a connection-scoped `latest_frame_b64` dict
2. Saves the decoded JPEG to `frontend/public/temp/latest_frame.jpg` for debugging
3. Forwards to Gemini via `send_realtime_input` (unchanged)

The frame persists for the lifetime of the WebSocket connection. Each new PTT press
overwrites it with the latest frame.

### `generate_edited_image` Tool
New tool separate from the existing `generate_image` (text-to-image):

| Property | Value |
|---|---|
| **Params** | `prompt` (str) — the edit instruction |
| **Model** | `gemini-2.0-flash-exp` with `response_modalities=["TEXT", "IMAGE"]` |
| **Input** | Cached `latest_frame_b64` (JPEG) + prompt text |
| **Output** | Edited image saved to `frontend/public/generated/{timestamp}_edit.png` |
| **Frontend** | Sends `generated_image` payload (same as `generate_image`) |
| **DEMO_MODE** | Sleep 3s, return cached `demo_cache/demo_edit.png` |

**Dispatch**: Because `generate_edited_image` needs the connection-scoped `latest_frame_b64`,
it's dispatched specially in `egress()` rather than through the generic `TOOL_HANDLERS` dict:
```python
if name == "generate_edited_image":
    result_str = await handle_generate_edited_image(args, websocket, latest_frame_b64["data"])
```

### System Instruction Update
Added `IMAGE EDITING` block:
- Tells the agent the frame is auto-captured on spacebar (don't ask user to screenshot)
- Directs to `generate_edited_image` for edit/reimagine/stylize requests
- Distinguishes from `generate_image` (text-only, no source frame)

### Key Files Modified
- `backend/server.py` — `latest_frame_b64` session state, vision frame caching, `generate_edited_image` tool declaration + handler, system instruction update
- `frontend/src/VoiceCompanion.tsx` — Auto-capture in `startTalking`

### Post-Implementation Fix: Merged Image Tools
After testing, Gemini consistently called `generate_image` (text-only) instead of
`generate_edited_image` (frame-based) when asked to edit scenes. Having two similar image
tools confused the model's tool selection.

**Fix**: Merged both into a single `generate_image` tool that automatically includes the
cached video frame as source input when one exists. Deleted `generate_edited_image`
entirely. The handler now:
- If `latest_frame_b64` exists: passes `[frame_jpeg, prompt]` to the model (edit mode)
- If no frame: passes `[prompt]` only (text-to-image mode)
- Logs `🎨 [Image]: Editing cached frame...` vs `🖼️ [Image]: No cached frame...`
- Model: `gemini-2.0-flash-exp-image-generation`
- Saves all results to `frontend/public/generated/{timestamp}_{edit|gen}.png`

Also added a `generated_image` handler in the frontend (`VoiceCompanion.tsx`) with a
full-screen overlay: dark backdrop, centered image, red X dismiss button. State:
`generatedImage: { src, mime } | null`.

## 2026-03-08 — Task 2.6: Deep Research, Stranger Things Lorebook

### Stranger Things Lorebook
Created `frontend/src/lorebook_stranger_things.json` with 4 timed entries covering a
Stranger Things S4 action sequence:

| Time | Content |
|---|---|
| 10.5–12.5s | Lucas uses his childhood slingshot against the monster |
| 12.6–15.5s | Lucas closes his eyes in fear while aiming |
| 20.0–23.0s | Tactical balloon pop for distraction |
| 26.0–31.5s | The distraction works, creature is lured away |

Entries have no `audio_src` — the `LorebookEntry` interface was updated to make
`audio_src` optional. The sync loop guard was also updated: auto-explain mode now
requires `entry.audio_src` to be truthy before attempting `new Audio()`.

### Show Configuration
Updated `SHOW_MAP` for Stranger Things:
- `lorebook`: wired to `strangerThingsLorebook` import
- `timeOffset: 1800` (30:00) / `fakeDuration: 3060` (51:00) — clip appears at 30min in a 51min episode
- `defaultSubtitles: true` — starts in subtitle/context mode (no auto-pause), video plays continuously with subtitle overlays

### Deep Research Handler Update
Rewrote `handle_dispatch_deep_research` in `server.py`:

| Aspect | Before | After |
|---|---|---|
| Model | `gemini-3.1-pro` (may not exist) | `gemini-2.5-flash` (confirmed available) |
| Prompt | Generic "exhaustive deep-lore analysis" | Constrained: "max 3 short paragraphs, no markdown headers" |
| Report log | `print()` only | Also `send_log()` to frontend terminal |
| Return msg | Generic | "Tell the user you will text them the results" |

The `asyncio.create_task()` pattern is unchanged — the handler returns immediately to
Gemini Live so the agent can speak while research runs in the background.

### System Instruction Update
Updated `dispatch_deep_research` entry in TOOL USAGE: "If the user asks a deep lore
question, do NOT try to answer it fully yourself. Call dispatch_deep_research and
verbally tell the user: 'That's a deep topic. I'm running a background scan and will
text you the report.'"

### Key Files Modified
- `frontend/src/lorebook_stranger_things.json` — New (4 entries)
- `frontend/src/VoiceCompanion.tsx` — Import, SHOW_MAP wiring, optional `audio_src` guard
- `backend/server.py` — Research handler rewrite, system instruction update

## 2026-03-08 — Cloud Infrastructure PoC (Pre-Deadline Sprint)

### What was built
Created `cloud_infrastructure/` directory with two proof-of-concept scripts to
demonstrate the cloud-native deployment path described in the project pitch.

### Firestore Ingestion Script (`upload_to_firestore.py`)
Proves the **Asynchronous Ingestion Pipeline** from Amendment 11 (A2A Swarm
Architecture). Reads `lorebook.json` and uploads each timed cue entry as a
document to a Firestore `media_metadata` collection. Uses `cue_{start}` as
document IDs for idempotent re-runs. Rich emoji terminal logging matches the
project's existing console style.

### Cloud Run Deployment Script (`deploy_backend.sh`)
A `gcloud run deploy` command using CNCF Buildpacks (`--source ./backend`) —
no Dockerfile required. Includes `--set-env-vars` placeholders for
`GOOGLE_API_KEY`, `Maps_API_KEY`, and `DEMO_MODE`. Configured for
`us-central1`, port 8000, 512Mi memory, 300s timeout.

### Key Files Created
- `cloud_infrastructure/upload_to_firestore.py` — Firestore ingestion PoC
- `cloud_infrastructure/deploy_backend.sh` — Cloud Run deployment script
