# REBUILD PROMPTS — Hackathon Day Execution Plan

Each prompt is self-contained and testable. Do NOT skip ahead. Confirm each step works before moving to the next.

**Pre-requisite**: Drop USB assets into a fresh folder. Set up `.env` with `GOOGLE_API_KEY`. Run `npm create vite@latest frontend -- --template react-ts` and `pip install fastapi uvicorn websockets google-genai python-dotenv`.

---

## Prompt 1: Project Scaffold & Tailwind
> Read CLAUDE.md. Scaffold the project structure:
> - `backend/server.py` — empty FastAPI app with a health check endpoint
> - `frontend/` — Vite React TypeScript app
> - Install and configure Tailwind CSS with the `@tailwindcss/vite` plugin
> - Set base body styles: `bg-[#141414]`, white text, Helvetica Neue font stack
> - Confirm: `npm run dev` serves a blank dark page, `uvicorn server:app` returns 200 on health check

**Test**: Browser shows dark page. Backend health check works.

---

## Prompt 2: Backend WebSocket Proxy to Gemini Live
> Read CLAUDE.md and PROJECT_JOURNAL.md Phase 2.1. Create the FastAPI WebSocket endpoint at `/ws/companion` that:
> 1. Accepts a WebSocket connection
> 2. Opens a single persistent Gemini Live session using `client.aio.live.connect(model="gemini-2.5-flash-native-audio-latest")`
> 3. Config: Puck voice, manual VAD (`automaticActivityDetection: disabled`), `response_modalities=["AUDIO"]`
> 4. Routes binary audio from the frontend to Gemini via `send_realtime_input(audio=...)`
> 5. Routes JSON `activityStart`/`activityEnd` via `send_realtime_input(activity_start=...)`
> 6. Streams Gemini's audio response bytes back to the frontend
> 7. Sends `{"type": "agent_finished_speaking"}` on `turn_complete`
> 8. CRITICAL: Add `os.environ.pop("GOOGLE_GENAI_USE_VERTEXAI", None)` after `load_dotenv()` — the .env may contain this flag which silently breaks API key auth
> 9. CRITICAL: Do NOT use `send_client_content` anywhere — it corrupts multi-turn when mixed with `send_realtime_input`
> 10. Add `send_log(ws, message)` helper that sends `{"type": "terminal_log", "message": msg}` to the frontend
> 11. Add the SYSTEM_INSTRUCTION as a passive observer persona with phonetic fillers and 1-2 sentence response cap
>
> Do NOT add any tools yet. Just the basic audio proxy.

**Test**: Connect via a WebSocket client or browser console. Confirm Gemini session opens (green log).

---

## Prompt 3: Frontend — Video Player + AudioWorklet + WebSocket
> Read CLAUDE.md and PROJECT_JOURNAL.md Phase 4. Create:
> 1. `frontend/public/pcm-processor.js` — AudioWorklet that accumulates 16kHz float32 samples, clips to [-1,1], quantizes to 16-bit signed int LE, posts ArrayBuffer chunks every 1600 samples (100ms)
> 2. `frontend/src/VoiceCompanion.tsx` — component with:
>    - `<video>` element playing a local MP4 (`/rick_morty.mp4`)
>    - WebSocket connection to `ws://localhost:8000/ws/companion` with `binaryType = 'arraybuffer'`
>    - `AudioQueueManager` class: receives 24kHz PCM from server, reverse-quantizes to float32, schedules `AudioBufferSourceNode`s sequentially, `flush()` on interruption
>    - Spacebar push-to-talk: keydown sends `activityStart` JSON + starts mic capture via AudioWorklet, keyup sends `activityEnd` + suspends capture context
>    - Auto-capture video frame as JPEG on every spacebar press (draw to offscreen canvas, send as `vision_frame`)
>    - Red border pulse when talking
>    - `isAgentActive` state controlling WebSocket lifecycle (passed as prop)
> 3. `frontend/src/App.tsx` — renders `<VoiceCompanion />`
>
> Keep it minimal. No lorebook, no Netflix UI, no tools yet.

**Test**: Hold spacebar, speak, release. Gemini responds with audio. Works for multiple turns.

---

## Prompt 4: Netflix Clone UI
> Read PROJECT_JOURNAL.md Phase 5. Redesign `App.tsx` as a StreamFlix clone:
> - Fixed navbar with "StreamFlix" wordmark, nav links, profile avatar toggle (controls `isAgentActive`)
> - Hero section with gradient overlay and Play button
> - Two horizontal scroll rows of show thumbnail cards with hover scale effect and badge overlays
> - Show cards: Rick and Morty, Stranger Things, Supernatural, Better Call Saul, Brooklyn Nine-Nine, Young Sheldon, Breaking Bad
> - Clicking a card sets `activeShow` state, transitions to `<VoiceCompanion showId={activeShow} />`
> - Back arrow in VoiceCompanion returns to browse mode
> - Agent profile toggle works on both home screen and video player (lifted state)
>
> Use the thumbnail images from `/thumnail/` folder.

**Test**: Browse page renders. Clicking Rick and Morty loads video. Profile toggle activates agent.

---

## Prompt 5: Netflix Player Controls Overlay
> Read PROJECT_JOURNAL.md Phase 5 (cont.). Add a Netflix-style `group-hover` controls overlay to VoiceCompanion:
> - Top: back arrow + agent profile toggle with red glow ring
> - Bottom: gradient bar with play/pause, 10s skip, volume mute, time display, show title, CC toggle, fullscreen
> - Red progress bar with hover scrub handle
> - Fake timeline: `SHOW_MAP` with `timeOffset` and `fakeDuration` per show so clips appear mid-episode
>   - Rick and Morty: timeOffset=2505 (41:45), fakeDuration=2786 (46:26)
>   - Stranger Things: timeOffset=1800 (30:00), fakeDuration=3060 (51:00)
>   - Supernatural: timeOffset=1500 (25:00), fakeDuration=2640 (44:00)
> - Video filenames: `/rick_morty.mp4`, `/Stranger_Things.mp4`, `/Supernatural.mp4`
> - Swarm Terminal: floating `absolute bottom-20 right-8` green-on-black monospace log overlay, only visible when agent is active

**Test**: Controls appear on hover. Progress bar shows fake mid-episode time. Terminal shows logs.

---

## Prompt 6: Lorebook Sync Loop + Dual-Track Cues
> Read PROJECT_JOURNAL.md Phase 5-8. Add the lorebook system:
> 1. Import lorebook JSON files per show (rick_morty from `lorebook.json`, supernatural from `lorebook_supernatural.json`, stranger_things from `lorebook_stranger_things.json`)
> 2. `requestAnimationFrame` sync loop: track `video.currentTime`, detect boundary crossings using an index pointer
> 3. On boundary crossing, send `{"type": "context_update", "text": entry.ai_context}` to backend (logged only, never forwarded to Gemini)
> 4. Two viewing modes controlled by `pauseOnCueRef` and `showSubtitles`:
>    - Auto-explain (default for Rick and Morty): pause video, play pre-cached WAV from `entry.audio_src`, resume on `audio.onended`. Fallback to browser TTS if WAV missing.
>    - Subtitles (default for Stranger Things, Supernatural via `defaultSubtitles: true`): keep playing, show `subtitle_text` overlay
> 5. `audio_src` is optional in the interface — guard against undefined
> 6. Backend `context_update` handler: LOG ONLY, never call `send_client_content`
> 7. Subtitle overlay: `text-shadow` for readability, positioned above controls

**Test**: Play Rick and Morty — video auto-pauses, WAV plays, resumes. Play Stranger Things — subtitles appear without pausing.

---

## Prompt 7: Tool Registry (Declarations Only)
> Read PROJECT_JOURNAL.md Phase 2.1 and Task 2.3-2.6. Add ALL tool declarations to the Gemini Live config in server.py. Declare these in `types.Tool(function_declarations=[...])`:
> 1. `update_ui_preference` — element (str), enabled (bool)
> 2. `generate_sensory_graph` — media_title (str)
> 3. `dispatch_deep_research` — query (str), phone_number (str)
> 4. `execute_dynamic_script` — instruction (str), save_name (str)
> 5. `generate_image` — prompt (str). Description must say "auto-includes current video frame as source"
> 6. `trigger_post_watch_breakdown` — media_title (str)
> 7. `request_mouse_point` — prompt_text (str)
> 8. `load_custom_script` — filename (str)
>
> Add stub handlers that return `{"status": "ok", "message": "stub"}` for each. Wire into TOOL_HANDLERS dict.
> Update SYSTEM_INSTRUCTION with all tool descriptions, IMAGE EDITING block, DYNAMIC SCRIPTING block, ITERATIVE REFINEMENT block, and deep research behavioral directive.
>
> Do NOT implement the real logic yet — just declarations and stubs.

**Test**: Hold spacebar, ask "generate a sensory graph". Terminal should show the tool call with stub response.

---

## Prompt 8: Tool Implementations — UI + Post-Watch + Mouse Point
> Implement the simple/instant tools:
> 1. `update_ui_preference`: Send `{"type": "ui_preference", element, enabled}` to frontend. Frontend handler toggles `pauseOnCueRef`/`showSubtitles` for subtitles mode switching.
> 2. `trigger_post_watch_breakdown`: Send `{"type": "post_watch_breakdown", media_title}` to frontend. Frontend shows a split-screen theory dashboard with numbered analysis points.
> 3. `request_mouse_point`: Send `{"type": "request_mouse_point", prompt_text}` to frontend. Frontend enables crosshair cursor, captures frame+coords on click, sends as `vision_frame`.

**Test**: Ask agent to "turn on subtitles" — verify mode switches. Ask for "post watch breakdown" — dashboard appears.

---

## Prompt 9: Tool Implementation — Image Generation
> Implement `generate_image` with vision frame support:
> 1. Add connection-scoped `latest_frame_b64` dict in the WebSocket handler
> 2. `vision_frame` handler in ingress: cache the Base64, save to `temp/latest_frame.jpg`, forward to Gemini
> 3. `generate_image` handler: dispatch specially in egress (needs frame_b64 arg)
>    - If frame exists: pass `[frame_jpeg, prompt]` to `gemini-2.0-flash-exp-image-generation` with `response_modalities=["TEXT","IMAGE"]`
>    - If no frame: text-only generation
>    - Save result to `frontend/public/generated/{timestamp}_{edit|gen}.png`
>    - Send `{"type": "generated_image", image_base64, mime_type}` to frontend
>    - DEMO_MODE: return cached `demo_cache/demo_edit.png`
> 4. Frontend: `generated_image` handler sets `generatedImage` state, renders full-screen overlay with dismiss button

**Test**: Hold spacebar, ask "make this scene anime style". Image overlay appears with edited frame.

---

## Prompt 10: Tool Implementation — Dynamic Scripting (Generator-Executor)
> Implement `execute_dynamic_script` with the full pipeline:
> 1. `_slug_from_text(text)`: derive filesystem-safe name from instruction text (first 5 words >2 chars)
> 2. `_next_version(scripts_dir, base_name)`: auto-version to `_v2`, `_v3` if file exists
> 3. Handler supports both old params (`script_code`/`script_description`) and new (`instruction`/`save_name`)
> 4. Fast path: if `script_code` present, save + execute directly via `subprocess.run(timeout=30)`
> 5. Generator path: call `gemini-2.5-flash` with code-gen prompt, strip markdown fences, save, execute
> 6. Save all scripts to `frontend/public/user_scripts/{name}.py`
> 7. After execution, send `{"type": "script_result", "text": output}` to frontend
> 8. Frontend: `script_result` handler speaks results via `window.speechSynthesis`
> 9. DEMO_MODE: sleep 2s, execute pre-cached script

**Test**: Ask agent "how long would it take to drive from LA to NYC". Script should save, execute, results spoken aloud.

---

## Prompt 11: Tool Implementation — Load Custom Script + Deep Research
> 1. `load_custom_script` handler: check `user_scripts/{filename}`, fallback to `demo_cache/`, list available files on error
> 2. `dispatch_deep_research` handler: `asyncio.create_task` wrapping async inner function
>    - Live: call `gemini-2.5-flash` with constrained prompt ("max 3 short paragraphs, no markdown headers")
>    - Save to `demo_cache/research_cache.md`
>    - Log report preview to frontend via `send_log()`
>    - DEMO_MODE: sleep 10s, read cached file
>    - Return immediately: `{"status": "dispatched"}`

**Test**: Ask a deep lore question. Agent should say "I'll text you the results." Terminal shows research dispatched + report preview.

---

## Prompt 12: Tool Implementation — Sensory Graph + TTS Cue Generator
> 1. `generate_sensory_graph`: use matplotlib to render intensity graph, save to `demo_cache/graph_cache.png`, return Base64. DEMO_MODE: sleep 3s, load cached.
> 2. Backend `generate_cue_audio` handler (not a Gemini tool — triggered by frontend):
>    - Uses `gemini-2.5-flash-preview-tts` with Puck voice to generate WAV from text
>    - Saves to `frontend/public/audio/{filename}.wav` (24kHz mono 16-bit PCM)
>    - Frontend requests this when a WAV is missing and browser TTS fallback fires

**Test**: Ask for a sensory graph — image should appear. Delete a WAV file, play video — TTS fallback fires and WAV regenerates.

---

## Prompt 13: Lanturn Protocol (Shift+Click Vision)
> Add the secondary vision capture method:
> - `Shift+Click` on the video: extract frame as JPEG + normalized X/Y coordinates
> - Send as `{"type": "vision_frame", data, coordinates}` over WebSocket
> - If `showCrosshair` is true (from `request_mouse_point` tool), regular click also captures
> - Auto-dismiss crosshair after capture

**Test**: Shift+click on video, ask "what is this character holding?" Agent should answer based on the frame.

---

## Prompt 14: DEMO_MODE Hardening
> Add the `DEMO_MODE` environment variable toggle:
> - When `true`: all heavy tools skip live API calls, load from `demo_cache/`
> - Deterministic sleep delays: research=10s, graph=3s, script=2s
> - Verify all demo_cache files exist: `graph_cache.png`, `research_cache.md`, `scripts_cache.py`, audio WAVs
> - Log `🎭 [Stage Mode]` for every cache hit

**Test**: Set `DEMO_MODE=true` in .env. Run through each tool — all should work offline using cached files.

---

## Prompt 15: Final Polish & Edge Cases
> 1. Handle `{"type": "interrupted"}` from Gemini: flush AudioQueueManager on frontend
> 2. Catch both `WebSocketDisconnect` and `RuntimeError` in backend ingress
> 3. Agent teardown: close WebSocket, flush audio, stop media stream, null all refs
> 4. Video auto-play on mount with `canplay` event listener
> 5. Click-to-play/pause on video area (when not in crosshair mode)
> 6. CC toggle button in controls bar
> 7. `agent_finished_speaking` auto-resumes video in PASSIVE mode
> 8. Kill cue audio + speechSynthesis on PTT barge-in

**Test**: Full end-to-end demo walkthrough. All three shows. All tools. Multi-turn voice. Mode switching.

---

## USB Drive Checklist
```
hackathon-assets/
├── CLAUDE.md
├── PROJECT_PITCH.md
├── PROJECT_JOURNAL.md
├── REBUILD_PROMPTS.md          ← this file
├── media/
│   ├── rick_morty.mp4
│   ├── Stranger_Things.mp4
│   └── Supernatural.mp4
├── lorebooks/
│   ├── lorebook.json           (Rick and Morty, 7 entries)
│   ├── lorebook_stranger_things.json (4 entries)
│   └── lorebook_supernatural.json   (4 entries)
├── demo_cache/
│   ├── graph_cache.png
│   ├── research_cache.md
│   └── scripts_cache.py
├── audio/
│   ├── rick_cue_1.wav through rick_cue_7.wav
│   └── supernatural_cue_1.wav through supernatural_cue_4.wav
└── thumnail/
    ├── profile.jpg
    ├── thumnail-rick-and-morty.jpg
    ├── thumnail-stranger-things.jpg
    ├── thumnail-supernatural.jpg
    └── ... (other show thumbnails)
```
