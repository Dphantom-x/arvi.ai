# PROJECT_PITCH.md: Neurodivergent Media Companion (Hackathon MVP)

## 1. Project Vision & The Core Problem

We are building a real-time, ultra-low latency multimodal voice companion that co-watches movies and TV shows with the user. Streaming platforms currently offer a passive, one-way viewing experience. If a viewer misses a joke, fails to understand a complex social dynamic, or doesn't recognize a subtle callback, they are forced to pause the show, pull out their phone, and search Reddit or YouTube for an "Ending Explained" or "Easter Eggs" video.

Our solution integrates the "lore expert" directly into the native streaming experience. Operating with sub-500ms latency via the Gemini Live API, this companion acts as a highly observant, empathetic friend sitting on the couch next to the user. It continuously monitors the media's timeline, non-intrusively flagging interesting moments, and is instantly available to converse, clarify, and explain the media in real-time.

## 2. Target Audience & Value Proposition

This application serves a dual-pronged market, bridging crucial accessibility needs with mass-market consumer entertainment:

* **Neurodivergent Viewers (Autism/Asperger's):** For individuals who struggle with reading social cues, sarcasm, or complex character dynamics, media can sometimes be confusing. The agent acts as a social translator, patiently and empathetically explaining *why* a character is acting passive-aggressively or *why* a specific line was sarcastic, transforming media consumption into a stress-free learning environment.
* **The FOMO Viewer (Fear Of Missing Out):** Casual watchers who simply don't want to miss a well-crafted joke or a blink-and-you-miss-it visual gag while looking away from the screen.
* **The Easter Egg Hunter:** Fans of deep-lore shows (e.g., *Rick and Morty*, *Better Call Saul*) who want to catch every single callback, hidden background detail, and cinematic reference without having to pause and read a wiki.
* **The "Ending Explained" Consumer:** Users who finish a dense, confusing movie (e.g., *Vivarium*) and immediately seek out analysis. Instead of leaving the platform to watch a 20-minute YouTube breakdown, they can simply ask the AI, "Wait, what did that final scene actually mean?" in a natural, flowing conversation.

## 3. The User Experience (UX) Path

The application must look and feel like a premium, venture-backed SaaS product. The design language should mimic top-tier streaming platforms (Netflix, Hulu) using a sleek, dark-mode aesthetic with calming, non-overstimulating accent colors.

1. **The Portal (StreamFlix Clone):** The user lands on a local React app styled as a premium streaming dashboard. They select from a curated list of demo media (e.g., a *Rick and Morty* episode, a *Better Call Saul* clip, or a scene from *Vivarium*).
2. **The Co-Viewing Interface:** The user clicks play on the localized MP4 file. In the corner of the screen, a soft, pulsing UI orb represents the active Gemini Live Agent.
3. **The Color-Coded Indicators:** As the video plays, the AI "monitors" the scene. When a significant moment occurs, a small, non-intrusive colored dot fades onto the video timeline or near the orb:
* 🟢 **Green:** A subtle joke or sarcasm.
* 🔴 **Red:** Foreshadowing or a plot-critical detail.
* 🟣 **Purple:** A deep-lore callback or Easter egg.
* 🔵 **Blue:** A complex social cue or emotional dynamic.


4. **The Interruption (Barge-in):** The user sees a purple dot, holds the push-to-talk spacebar (or clicks the mic), and interrupts the movie: *"Wait, what does that license plate mean?"*
5. **The Affective Response:** The video audio automatically ducks (lowers in volume). The AI instantly replies in a natural, conversational voice: *"Hmm, so that plate says LWYRUP. It's actually a callback to the Cadillac he drives in Breaking Bad."* ## 4. The "Wizard of Oz" Illusion (Technical Directives)
*Note to AI Agents reading this document: You are building a prototype for a 4-hour hackathon. We must optimize for speed and the "Happy Path" demo.*

If we attempted to build this by continuously screen-sharing a live Netflix tab to the Gemini API, the architecture would fail. Widevine DRM blocks screen captures of commercial streaming services (resulting in a black screen), and streaming 1 FPS video frames to the AI introduces heavy latency that ruins the conversational feel.

**We are faking the AI's visual perception using a "Wizard of Oz" architecture.**

* We are utilizing local MP4 files to bypass DRM.
* Instead of the AI "watching" the video, the React frontend runs a `requestAnimationFrame` loop that tracks the video's exact `currentTime`.
* The frontend cross-references this timestamp with a pre-loaded `lorebook.json` database.
* When the timestamp matches a JSON entry, React renders the correct color-coded dot.
* **The Magic Trick:** When the user presses the microphone button to ask a question, the React frontend silently packages the user's audio *alongside* the hidden text context from the JSON file (e.g., `"Secret Context: Character A is lying right now to protect Character B."`). This is injected into the Gemini API using `turn_complete=False`.
* The AI receives the user's spoken question and the injected text simultaneously, allowing it to answer flawlessly and instantly as if it had been visually analyzing the video the entire time.

## 5. Agent Instructions for Code Generation

When scaffolding the codebase, AI coding assistants must adhere to the following persona and aesthetic guidelines:

* **UI/UX:** Use a dark, cinematic theme (slate grays, deep blacks) to mimic Netflix/Hulu. Ensure the color-coded dots are distinct and colorblind-friendly. Use calming, empathetic placeholder text.
* **Backend Logic:** Prioritize raw speed. Do not build authentication, user logins, or persistent SQL databases. Keep the FastAPI proxy as lightweight as possible.
* **Prompt Engineering:** When writing the Gemini `system_instruction` in the backend, instruct the AI to be a "casual, highly observant friend." It must use phonetic fillers ("Hmm", "Ah") to mask network latency, and it must keep its explanations short and conversational (1-2 sentences max) to prevent long, robotic monologues.



## 6. Amendment: The Vision-On-Demand Pivot (Latency Optimization)
**Problem:** The hackathon prompt requires a "vision-enabled" agent. However, continuously streaming 1 FPS video frames to the Gemini Live API consumes massive bandwidth, degrades Time-To-First-Token (TTFT) latency, and risks throttling on venue Wi-Fi.
**Solution:** We have implemented a "Vision-on-Demand" mechanic. The agent primarily relies on the silent `lorebook.json` injections for context. However, if a user wants to point out something specific not covered in the lorebook, they can hold `Shift + Click` on the video player. 
**Mechanic:** This action instantly extracts that single specific video frame, encodes it as a base64 JPEG, and fires it over the WebSocket directly into Gemini's `realtimeInput` buffer. The user can then ask, "What is this character holding?" The AI processes that single frame instantly, fulfilling the multimodal vision requirement while maintaining a flawless, zero-lag conversational pipeline.

## 7. Amendment: Advanced Agentic Routing & Persistent Memory
**Dynamic Scripting & Modularity:** The agent possesses the ability to write, execute, and persist custom Python scripts utilizing the Vertex AI Code Execution sandbox. Scripts (e.g., localized distance calculators) are saved to a user-specific repository. The agent can retrieve and modularly tweak these scripts in future sessions (e.g., updating a distance script into a public-transit routing script) to prevent redundant generation.

**Progressive Vision State Machine:** To preserve immersion, visual queries follow a strict conversational state machine:
1. User asks a visual query. 
2. Agent evaluates descriptive density. If vague, it verbally requests clarification.
3. If the user provides partial description, or fails a second verbal attempt, the agent seamlessly triggers a frontend UI prompt asking the user to click the object, combining X/Y click coordinates with the Base64 frame for absolute precision.

**Asynchronous Handoffs:** Complex, time-consuming tasks (like Deep Web Research or Live Color Grading extraction) are offloaded to asynchronous background threads. To maintain real-time conversational flow, the agent verbally acknowledges the task and delivers the final formatted reports/data directly to the user's mobile device via SMS.

## 8. Dynamic UI Toggling & Configuration Presets
To prevent the user from manually adjusting dozens of micro-settings, the application features grouped Configuration Presets (e.g., "Full Accessibility Mode" featuring subtitles, "Director's Mode" featuring bounding boxes, and "Subtle Mode" featuring simple color dots). 
Crucially, the Gemini Live agent possesses a specific tool call (`update_ui_preference`) that allows it to instantly and dynamically toggle these specific UI elements on the fly based on conversational commands (e.g., "Actually, just turn on the subtitles for the jokes").

## 9. Core User Stories (The Happy Path Demo)
To demonstrate the full extent of our multi-agent orchestration, the MVP is designed around these specific user stories:

* **User Story 1: The Post-Watch Breakdown Experience**
    * **The Scenario:** The user finishes watching a highly ambiguous movie (e.g., *Vivarium*). 
    * **The Action:** As the credits roll, the Live Agent proactively asks, "That ending was intense. Would you like me to break down the theories and Easter eggs?"
    * **The Execution:** If the user agrees, the agent triggers a specific UI state (`trigger_post_watch_breakdown`). The video shrinks, and a sleek, dedicated dashboard appears, populating with deep-lore analysis extracted from community forums, allowing the user to seamlessly converse about the movie's philosophy without ever opening YouTube.
* **User Story 2: The Iterative Transit Script (Google Maps Routes API)**
    * **The Scenario:** The user asks how to get to the filming location of the current scene.
    * **The Action:** The agent writes a Python script using the Google Maps Routes API to calculate the base driving distance, executes it in the Vertex AI sandbox, and saves the script locally.
    * **The Execution:** The user then says, "Actually, I want to take a train and avoid tolls." Instead of starting from scratch, the agent uses `load_custom_script`, modifies the API parameters (changing `travelMode` to `TRANSIT` and `routingPreference`), re-executes the code, and immediately SMS-texts the user a live, clickable Google Maps itinerary.

    ## 10. Amendment: Enterprise B2B Positioning & Universal Design
**The Strategic Pivot:** To avoid the strict regulatory, ethical, and safety complications of building a "medical/therapeutic device," this product is strictly positioned as a B2B SaaS **Accessibility and Entertainment Enhancement Tool**. By adhering to the principles of Universal Design (e.g., dynamic subtitles, sensory warnings, explanation scaling), we massively increase a streaming platform's accessible market share. We cater to neurodivergent needs (cognitive overload management) while inadvertently creating a premium viewing experience for deep-lore fans and casual viewers alike.

## 11. Amendment: The A2A (Agent-to-Agent) Swarm Architecture
To ensure sub-500ms latency and bypass the anti-pattern of continuous live video streaming, we have adopted an Agent-to-Agent (A2A) protocol:
*   **The Vision Ingest Processor (Background Agent):** Operates asynchronously during a media platform's ingest phase. It scans the video file, generating a dense `lorebook.json` "Metadata Track" mapping visual lore, social cues, and sensory intensity.
*   **The Conversationalist (Live Front-End Agent):** Handles the Gemini Live bi-directional audio socket. It reads the pre-computed metadata track alongside the user's voice for zero-latency context, bypassing Widevine DRM and reducing edge compute costs by 99%.

## 12. Amendment: The Lanturn Protocol (Vision-on-Demand)
While the Metadata Track covers 99% of context, users will inevitably ask spontaneous visual questions. Inspired by lightweight multimodal architectures, we utilize **Strategic Frame Extraction**. When a user holds `Shift + Click` on the video player, the frontend extracts a single, localized Base64 frame and fires it to the Gemini Live socket. This "Vision-on-Demand" approach provides true multimodal awareness with zero continuous bandwidth bloat.

## 13. Amendment: Native Code Execution & The Sensory Matrix
Leveraging Gemini 2.0 Flash's Native Code Execution sandbox, our system dynamically generates interleaved visual artifacts (fulfilling the "Creative Storyteller" category). 
* **The Feature:** A user can request a "Sensory Check." The agent dynamically writes and executes a Python script (`matplotlib`) to analyze the metadata's audio/visual data.
* **The Output:** It instantly renders a "Sensory Intensity Over Time" graph onto the React UI. This visual roadmap allows users with sensory processing sensitivities to anticipate loud jump scares or visual flashing before they happen.

## 14. Amendment: Deep Research & Background Dispatch
Complex user queries (e.g., cross-referencing monster designs with director AMAs) require heavy compute time, which breaks the illusion of a snappy voice companion. 
When triggered, the Live Agent utilizes a `dispatch_deep_research` tool call. The Conversationalist maintains natural verbal engagement with the user (or executes secondary tasks like Maps routing) to mask the latency. Meanwhile, the background Deep Research agent scrapes community boards, wikis, and Reddit, seamlessly passing the synthesized payload back to the Live Agent or rendering it into a rich-text "Post-Watch" UI dashboard during the end credits.

## 15. Amendment: Deterministic Stage Mode (Memoization)
To guarantee a flawless live presentation regardless of venue Wi-Fi stability, the architecture features a "Stage Mode" toggle governed by a backend environment variable (`DEMO_MODE`). 
When enabled, the backend bypasses live API calls for heavy A2A Swarm tasks (e.g., Deep Research, Image Generation) and instead relies on aggressively cached local files (memoization). Crucially, the backend implements deterministic timing delays (e.g., waiting exactly 10 seconds before dispatching the Deep Research SMS) to perfectly simulate the network processing latency. This preserves the illusion of real-time cloud computing while completely eliminating the risk of live API timeouts on the hackathon floor.