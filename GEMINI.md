# Project: Neurodivergent Media Companion (Hackathon MVP)

## Core Execution Philosophy
We are building a "Wizard of Oz" MVP. We prioritize sub-500ms latency and raw execution speed over complex enterprise frameworks. Do NOT use the Google Agent Development Kit (ADK). 

## Architectural Constraints
1. **Backend (Python)**: Use FastAPI and `websockets`. Connect to Gemini using the raw `google-genai` SDK (`client.aio.live.connect`). 
2. **Frontend (React/Vite)**: Must use the Web Audio API (`AudioWorklet`). Capture microphone input, downsample to strictly 16kHz, quantize to 16-bit PCM, encode to Base64, and stream via WebSocket.
3. **VAD Control**: Explicitly disable Gemini's server-side Voice Activity Detection (`automaticActivityDetection: { disabled: true }`) in the setup payload. Rely entirely on a frontend push-to-talk button emitting `activityStart` and `activityEnd` signals.
4. **The Lorebook**: The system must bypass computer vision by reading a local `lorebook.json` file. The frontend will map the video's `currentTime` to the JSON file to inject silent `clientContent` strings into the WebSocket payload.

## Rules of Engagement
- Never read, write, or mention the `.env` file.
- Write functional, modular code. Avoid monolithic files.