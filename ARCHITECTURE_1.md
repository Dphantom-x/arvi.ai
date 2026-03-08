Architectural Blueprint for Ultra-Low Latency Multimodal Voice Companions: Integrating Gemini Live API with React and FastAPI1. Executive Architectural SummaryThe engineering of a real-time, ultra-low latency conversational artificial intelligence companion necessitates a fundamental architectural departure from traditional, sequential request-response web paradigms. Historically, voice agents relied on a cascaded pipeline consisting of Automatic Speech Recognition (ASR) or Speech-to-Text (STT), followed by a Large Language Model (LLM) for semantic processing, and finally a Text-to-Speech (TTS) engine for auditory generation. This sequential processing inherently accumulated latency at each discrete step, frequently resulting in round-trip times exceeding two to three seconds. Such delays critically fracture the illusion of a natural, synchronous human conversation.The advent of native multimodal architectures, such as the Gemini 2.5 Flash Native Audio model, circumvents these limitations by processing raw acoustic data natively within a single, unified neural network layer. This paradigm shift dramatically compresses the latency budget, enabling affective, real-time dialogue characterized by emotional intelligence, prosodic variation, and immediate responsiveness.This technical report provides an exhaustive, master-level blueprint for constructing a "Wizard of Oz" Minimum Viable Product (MVP) within the constrained parameters of a four-hour rapid prototyping environment. The specific operational mandate requires the deployment of a real-time voice agent capable of co-viewing a localized MP4 video alongside a human user, intelligently ingesting localized contextual metadata (lore), and engaging in natural, socially aware dialogue to explain social cues.The architecture is strictly constrained to utilize a React/Vite frontend for high-performance Document Object Model (DOM) and audio graph management, a Python FastAPI backend operating as an asynchronous multiplexing proxy, and the Google Gemini Live API utilizing the client.aio.live.connect method via the raw google-genai Software Development Kit (SDK). The deployment explicitly prohibits the use of the Google Agent Development Kit (ADK) and any vector database implementations, focusing entirely on a streamlined, stateful WebSocket architecture optimized for a sub-500 millisecond latency budget.To execute this illusion flawlessly, the system architecture must resolve four critical engineering challenges. First, it requires deterministic audio processing to capture microphone input, enforce strict downsampling to 16kHz, and quantize the signal to 16-bit Pulse-Code Modulation (PCM) within an isolated browser thread to satisfy Gemini's native ingestion constraints. Second, the system must achieve zero-interrupt context injection by synchronizing the <video> element's playback time with a localized lorebook.json file, silently streaming this context to the generative model without triggering unwanted conversational turns or halting the concurrent audio pipeline. Third, the architecture must support absolute interruptibility, managing the interrupted=true application programming interface (API) flag to instantaneously flush frontend playback buffers the moment the human user speaks over the artificial intelligence. Finally, the system must synthesize the "human" illusion through advanced prompt engineering, injecting non-lexical tokens and phonetic fillers to mask unavoidable network processing latency and simulate natural human backchanneling.By narrowing the scope exclusively to the "happy path"—bypassing authentication protocols, persistent database state management, and horizontal scaling considerations—the architecture presented herein optimizes entirely for raw throughput, minimal memory allocation overhead, and seamless multimodal alignment.2. Deconstructing the Latency Budget and Audio Protocol SpecificationsAchieving a sub-500 millisecond response time requires rigorous optimization across the entire network and computational stack. The latency budget is distributed across client-side digital signal processing, network propagation, backend asynchronous multiplexing, and the Time-To-First-Token (TTFT) generation of the Gemini Live API.The Gemini Live API imposes rigid, non-negotiable constraints on audio ingestion and egress formatting. Traditional web recording interfaces, such as the MediaRecorder API, natively output compressed audio formats (e.g., WebM, Ogg) and do not support the extraction of raw PCM data streams. Consequently, the frontend architecture must bypass higher-level abstractions and interface directly with the Web Audio API to manipulate raw floating-point audio buffers.Component / Pipeline StageRequired SpecificationRationale for ConstraintIngress Audio Format (Client to Server)Raw 16-bit PCM, Mono, Little-EndianRequired by Gemini Live API for native acoustic processing without transcoder overhead.Ingress Sample Rate16,000 Hz (16kHz)Matches the acoustic training distribution of the Gemini input tensor, ensuring optimal Voice Activity Detection (VAD) accuracy.Egress Audio Format (Server to Client)Raw 16-bit PCM, Mono, Little-EndianRaw bytes permit immediate playback via the Web Audio API without decoding delays associated with compressed formats.Egress Sample Rate24,000 Hz (24kHz)The native output resolution of the Gemini generative audio model.Network ProtocolSecure WebSockets (WSS)Stateful, bidirectional, full-duplex communication eliminates HTTP handshake overhead per transmission frame.To maintain the latency budget, the system must process audio in discrete, rapid chunks. Capturing and transmitting audio buffers every 50 to 100 milliseconds ensures that the generative model continuously receives a steady stream of acoustic data, allowing its internal VAD algorithms to detect the cessation of human speech almost instantaneously.3. The Ingress Audio Pipeline: Web Audio API and Deterministic QuantizationModern browser environments and hardware microphones typically capture audio at sample rates of 44.1kHz or 48kHz, representing the signal using 32-bit floating-point numbers. Transforming this high-fidelity signal into the required 16kHz, 16-bit PCM format requires precise digital signal processing implemented entirely within the client-side JavaScript execution environment.3.1 Establishing the Web Audio Context and Native ResamplingImplementing a manual polyphase downsampling filter or a Finite Impulse Response (FIR) filter in JavaScript introduces significant computational overhead and risks inducing latency spikes. The architecture circumvents this complexity by leveraging the browser's native C++ audio engine. By explicitly declaring the desired sample rate during the instantiation of the AudioContext, the Web Audio API automatically invokes highly optimized, hardware-accelerated resampling algorithms to convert the microphone's native rate down to the target 16kHz.The initialization phase must also request hardware-level echo cancellation and noise suppression. Failing to engage acoustic echo cancellation (AEC) will result in the microphone capturing the artificial intelligence's own spoken output from the computer's speakers, creating an infinite feedback loop where the model constantly interrupts itself or attempts to respond to its own generated dialogue.JavaScript// frontend/src/audio/audioCapture.js
export const initializeAudioContext = async () => {
    // Request hardware access with strict constraints for echo cancellation
    const mediaStream = await navigator.mediaDevices.getUserMedia({
        audio: {
            channelCount: 1,
            echoCancellation: true,
            noiseSuppression: true,
            autoGainControl: true,
            sampleRate: 16000 
        }
    });

    // Initialize the context strictly at 16kHz to force native browser resampling 
    const audioContext = new (window.AudioContext |

| window.webkitAudioContext)({
        sampleRate: 16000,
        latencyHint: 'interactive' 
    });

    const sourceNode = audioContext.createMediaStreamSource(mediaStream);
    return { audioContext, sourceNode, mediaStream };
};
3.2 Thread Isolation via AudioWorkletProcessorHistorical implementations of web audio manipulation relied on the ScriptProcessorNode, which executes its callback functions directly on the browser's main user interface thread. In a React application, the main thread is heavily utilized by Virtual DOM diffing, state reconciliations, and render cycles. If a heavy React re-render coincides with a ScriptProcessorNode callback, the audio processing is delayed, resulting in buffer underruns, audible clicking artifacts, and severe latency degradation.The contemporary standard necessitates the use of the AudioWorklet interface. The AudioWorkletProcessor executes strictly within an isolated background thread, ensuring that audio processing remains deterministic and immune to the main thread's performance fluctuations.The primary mathematical responsibility of this processor is quantization: converting the incoming 32-bit floating-point samples (which range continuously from -1.0 to 1.0) into discrete 16-bit signed integers (which range from -32,768 to 32,767). Furthermore, the Gemini API strictly requires these integer values to be formatted in little-endian byte order.The following JavaScript implementation must be saved as an independent module (e.g., pcm-processor.js) within the React application's public directory, allowing the AudioWorklet to fetch and compile it into the background thread.JavaScript// public/pcm-processor.js
class PCMProcessor extends AudioWorkletProcessor {
    constructor() {
        super();
        // Calculate the optimal buffer size for the chunking interval.
        // At 16,000 samples per second, 1,600 samples equate to exactly 100 milliseconds of audio.
        this.bufferSize = 1600; 
        
        // Pre-allocate the buffer to prevent Garbage Collection (GC) pauses during active processing.
        this.buffer = new Int16Array(this.bufferSize);
        this.framesRecorded = 0;
    }

    process(inputs, outputs, parameters) {
        const input = inputs;
        
        // Handle edge cases where the microphone stream is temporarily unavailable
        if (!input |

| input.length === 0) return true;

        const channelData = input; 
        
        for (let i = 0; i < channelData.length; i++) {
            // Apply hard clipping to constrain the floating-point value strictly between -1.0 and 1.0.
            // Values outside this bound will cause integer overflow during conversion, resulting in severe distortion.
            const sample = Math.max(-1, Math.min(1, channelData[i]));
            
            // Execute the quantization mathematics.
            // If the sample is negative, scale it against 0x8000 (32,768).
            // If the sample is positive, scale it against 0x7FFF (32,767).
            this.buffer = sample < 0? sample * 0x8000 : sample * 0x7FFF;

            if (this.framesRecorded === this.bufferSize) {
                // Slice the underlying ArrayBuffer to create an immutable copy for thread-safe transmission.
                // The underlying Int16Array automatically handles the endianness according to the host system architecture,
                // which is universally little-endian on modern x86 and ARM processors.
                const bufferPayload = this.buffer.buffer.slice(0);
                
                // Transmit the raw PCM ArrayBuffer across the message port to the main React thread.
                this.port.postMessage(bufferPayload, [bufferPayload]);
                
                // Reset the tracking counter to begin accumulating the next 100-millisecond chunk.
                this.framesRecorded = 0;
            }
        }
        
        // Return true to signal the audio engine to keep the processor alive and active.
        return true; 
    }
}

// Register the processor under a unique namespace for instantiation by the main thread.
registerProcessor('pcm-processor', PCMProcessor);
3.3 React Integration and the WebSocket Egress PipelineOnce the AudioWorkletProcessor completes the quantization, it dispatches the ArrayBuffer containing the little-endian 16-bit PCM data to the main React thread via the worklet's message port. The React component must intercept this payload and immediately dispatch it over an open binary WebSocket connection directed at the Python FastAPI backend.To optimize network throughput, the WebSocket protocol must be explicitly configured to transmit binary data (ArrayBuffer) rather than incurring the computational overhead of encoding the audio into Base64 strings on the client side. Base64 encoding inflates the data payload size by approximately 33%, consuming unnecessary network bandwidth and adding string manipulation overhead to the V8 JavaScript engine.JavaScript// frontend/src/components/VoiceCompanion.jsx
import React, { useRef, useEffect } from 'react';
import { initializeAudioContext } from '../audio/audioCapture';

const startRecordingPipeline = async (webSocketRef) => {
    const { audioContext, sourceNode } = await initializeAudioContext();
    
    // Asynchronously fetch and compile the processor script into the Worklet thread
    await audioContext.audioWorklet.addModule('/pcm-processor.js');
    
    // Instantiate the custom processor node
    const workletNode = new AudioWorkletNode(audioContext, 'pcm-processor');
    
    // Attach the event listener to intercept the ArrayBuffer payloads
    workletNode.port.onmessage = (event) => {
        const pcmBuffer = event.data; 
        
        // Ensure the WebSocket is fully established before attempting transmission
        if (webSocketRef.current && webSocketRef.current.readyState === WebSocket.OPEN) {
            // Transmit the binary ArrayBuffer directly to the FastAPI proxy
            webSocketRef.current.send(pcmBuffer);
        }
    };

    // Connect the microphone source to the processor, and optionally to the destination 
    // (connecting to destination is often required by browsers to keep the graph active, 
    // though the output is silent since the processor does not populate the output array).
    sourceNode.connect(workletNode);
    workletNode.connect(audioContext.destination);
    
    return { audioContext, workletNode };
};
4. The Synchronization Engine: Deterministic Video Context InjectionTo successfully execute the "Wizard of Oz" illusion, the artificial intelligence must appear to possess localized environmental awareness, observing and reacting to the same visual stimuli as the human user in real-time. Transmitting high-definition screen captures or continuous video frames to the generative model introduces immense bandwidth overhead, drastically exceeding the sub-500 millisecond latency budget and complicating the processing pipeline.The architecture resolves this bottleneck by implementing a synthetic, metadata-driven synchronization approach. The React frontend continuously monitors the local <video> element's playback timestamp, cross-references this temporal data against a predefined, localized JSON lorebook, and injects the corresponding textual metadata into the WebSocket stream precisely as the events unfold on the screen.4.1 The Physics of DOM Repaints and the Superiority of requestAnimationFramePolling a DOM element's property, such as HTMLMediaElement.currentTime, at high frequencies introduces significant risks of browser jank and performance degradation. Traditional JavaScript timing functions, most notably setInterval, operate entirely independently of the browser's hardware rendering cycle (VSync).Because setInterval relies on arbitrary operating system timer ticks, it frequently executes callbacks at sub-optimal moments during the render cycle. If the main thread is blocked by a heavy task, setInterval callbacks can stack up in the event queue, eventually executing in rapid succession once the thread clears. This leads to highly inaccurate timing measurements, excessive Garbage Collection (GC) pressure, and visible stuttering in the video playback.The architectural mandate strictly requires the use of the requestAnimationFrame (rAF) API. The browser's engine invokes the rAF callback immediately prior to the next scheduled repaint, guaranteeing that the currentTime measurement is flawlessly synchronized with the exact frame the user is currently perceiving on their monitor.Synchronization MechanismExecution Timing FoundationBackground Tab ThrottlingTemporal AccuracysetIntervalArbitrary OS timer ticksNo (results in unnecessary CPU drain)Poor (drifts significantly from VSync) requestAnimationFrameHardware-aligned VSyncYes (pauses completely in hidden tabs) Flawless (hardware-aligned to the display refresh rate) 4.2 Algorithmic Optimization for O(1) Lorebook LookupsThe lorebook.json file serves as the synthetic visual cortex for the AI companion, containing an array of timestamped semantic cues describing the video's progression. If the video is feature-length, this array may contain thousands of individual entries.Executing a standard JavaScript Array.prototype.find() or Array.prototype.filter() operation sixty times per second within the highly sensitive requestAnimationFrame loop requires O(N) time complexity, which will eventually devastate the main thread's performance as the dataset scales.To achieve optimal efficiency, the JSON data must be strictly structured as a sorted, chronological time-series. The React component must establish an internal state pointer to track the index of the currently active lore segment. By checking only the boundaries of the currently active index, the algorithm achieves an average continuous lookup time of O(1).lorebook.json Data Schema:JSON
4.3 The React Hook Implementation for Context InjectionThe following custom React Hook encapsulates the hardware-aligned synchronization loop. When the currentTime of the video crosses the threshold into a new chronological segment defined by the lorebook, the exact text context is formulated into a specifically formatted JSON payload and pushed to the Python backend over the persistent WebSocket connection.JavaScript// frontend/src/hooks/useVideoSync.js
import { useEffect, useRef, useState } from 'react';

const useVideoSync = (videoRef, webSocketRef, lorebook) => {
    const animationFrameRef = useRef(null);
    const currentIndexRef = useRef(0);
    const [currentCue, setCurrentCue] = useState(null);

    useEffect(() => {
        const executeSyncLoop = () => {
            if (!videoRef.current) return;
            
            const currentTime = videoRef.current.currentTime;
            const activeIndex = currentIndexRef.current;
            const activeSegment = lorebook[activeIndex];
            
            // O(1) Boundary Check: Verify if the playback is still within the current lore segment
            if (activeSegment && currentTime >= activeSegment.start && currentTime <= activeSegment.end) {
                // The temporal state has not crossed a boundary; terminate the callback early to conserve CPU cycles.
            } else {
                // A boundary has been crossed. 
                // For linear, uninterrupted playback, the pointer simply increments.
                // To account for user seeking or scrubbing, a fallback linear scan locates the new index.
                // In a production system with millions of entries, a binary search would replace this linear scan.
                let newIndex = lorebook.findIndex(entry => currentTime >= entry.start && currentTime <= entry.end);
                
                if (newIndex!== -1 && newIndex!== activeIndex) {
                    // Update the internal pointer to the new chronological segment
                    currentIndexRef.current = newIndex;
                    const newCue = lorebook[newIndex].cue;
                    setCurrentCue(newCue);
                    
                    // Push the metadata context update over the WebSocket to the Python proxy
                    if (webSocketRef.current?.readyState === WebSocket.OPEN) {
                        const payload = JSON.stringify({
                            type: 'context_update',
                            // Format the text to clearly delineate it as system-level context, 
                            // preventing the AI from confusing it with spoken user input.
                            text: ``
                        });
                        webSocketRef.current.send(payload);
                    }
                }
            }
            
            // Recursively schedule the next execution immediately prior to the next VSync repaint
            animationFrameRef.current = requestAnimationFrame(executeSyncLoop);
        };

        // Initialize the synchronization loop
        animationFrameRef.current = requestAnimationFrame(executeSyncLoop);
        
        // Cleanup function to cancel the animation frame upon component unmounting
        return () => cancelAnimationFrame(animationFrameRef.current);
    },);
    
    return currentCue;
};
5. Backend Orchestration: FastAPI and the Gemini Live API Asynchronous ProxyThe Python backend functions as an ultra-low latency, asynchronous multiplexing proxy, bridging the client-facing WebSocket connection from the React frontend with the secure, authenticated connection to the Google Gemini Live API. Because WebSocket connections are stateful and long-lived, traditional synchronous web frameworks (such as standard Flask or Django) will block the execution thread while waiting for network I/O, resulting in catastrophic latency scaling.The architecture mandates the use of FastAPI running on an Asynchronous Server Gateway Interface (ASGI) server, such as Uvicorn. The backend must rely heavily on Python's native asyncio library to multiplex the concurrent reading and writing of binary audio frames, JSON text events, and API control flags without blocking the underlying event loop.The system utilizes the modern google-genai Python SDK, specifically invoking the client.aio.live.connect context manager. This method establishes and maintains a persistent, bidirectional gRPC-backed WebSocket connection directly to Google's tensor processing infrastructure, bypassing the HTTP overhead of standard REST API endpoints.5.1 The Imperative of Silent Context Injection (turn_complete=False)A pivotal and highly complex component of the "Wizard of Oz" illusion involves injecting the video's metadata context into the model's memory without interrupting the natural flow of the human's ongoing speech.In standard generative conversational architectures, whenever text or audio is transmitted to the API, the system assumes the user has finished their "turn." The model immediately terminates its listening phase and begins generating a response based on the newly provided data. If the React frontend injects a lorebook text update while the human user is in the middle of speaking a sentence, a standard API call would instantly truncate the user's audio stream and force the AI to reply prematurely.To circumvent this destructive behavior, the architecture leverages the highly specialized turn_complete=False parameter within the send_client_content method of the google-genai SDK.When the FastAPI backend receives a JSON context update from the React frontend, it packages this text into a types.Content object and transmits it to Gemini with turn_complete=False. This instructs the model to silently append the new text to its internal context window without treating it as a signal to begin generating a response. The model continues to listen to the concurrent 16kHz audio stream. If the user subsequently asks, "Why is he shaking?", the model instantaneously cross-references the spoken query with the silently injected text context ("Character A looks nervous..."), resulting in a seamless, highly contextual response.5.2 The Comprehensive FastAPI Proxy BlueprintThe following blueprint delineates the exact Python logic required to fuse the continuous 16kHz binary audio stream with the asynchronous context_update events, multiplexing them into the Gemini Live session.Pythonimport asyncio
import json
import base64
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from google import genai
from google.genai import types
import os

app = FastAPI()

# Initialize the Native SDK client. 
# The application requires the GEMINI_API_KEY environment variable to be set for authentication.[24, 25]
client = genai.Client()

# Define the target model. The architecture requires a model that supports native audio processing.
MODEL_ID = "gemini-2.5-flash-native-audio-preview-12-2025" 

@app.websocket("/ws/companion")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    
    # Configure the Gemini Live connection parameters.
    # Restrict the model's output modality exclusively to audio to enforce the voice-only companion paradigm.[2, 26]
    config = types.LiveConnectConfig(
        response_modalities=
    )
    
    try:
        # Establish the persistent gRPC/WebSocket connection to the Gemini Live infrastructure 
        async with client.aio.live.connect(model=MODEL_ID, config=config) as session:
            
            async def process_ingress_from_frontend():
                """
                Continuously awaits data from the React frontend and routes it to Gemini.
                This function handles both binary audio frames and JSON text context updates.
                """
                try:
                    while True:
                        message = await websocket.receive()
                        
                        # Route 1: Handle high-frequency binary PCM audio data
                        if "bytes" in message:
                            raw_pcm_bytes = message["bytes"]
                            
                            # The google-genai SDK requires binary audio to be Base64 encoded before transmission.
                            # The MIME type must explicitly declare the sample rate to prevent the API from attempting incorrect resampling.[4, 5]
                            encoded_audio = base64.b64encode(raw_pcm_bytes).decode("utf-8")
                            
                            await session.send_realtime_input(
                                media=types.LiveRealtimeInput(
                                    data=encoded_audio, 
                                    mime_type="audio/pcm;rate=16000"
                                )
                            )
                            
                        # Route 2: Handle asynchronous JSON text payloads (Video context injection)
                        elif "text" in message:
                            payload = json.loads(message["text"])
                            
                            if payload.get("type") == "context_update":
                                textual_context = payload.get("text")
                                
                                # Package the string into a valid Content structure
                                content_part = types.Content(
                                    role="user",
                                    parts=[types.Part.from_text(text=textual_context)]
                                )
                                
                                # CRITICAL: Execute a silent context injection using turn_complete=False.
                                # This updates the latent memory without truncating the ongoing audio stream or forcing a reply.
                                await session.send_client_content(
                                    turns=[content_part], 
                                    turn_complete=False
                                )
                except WebSocketDisconnect:
                    pass

            async def process_egress_from_gemini():
                """
                Continuously awaits asynchronous responses and control flags generated by the Gemini API.
                """
                # Iterate over the asynchronous generator yielding server messages [4, 26]
                async for response in session.receive():
                    server_content = response.server_content
                    
                    if not server_content:
                        continue
                    
                    # Intercept Control Flag: Handle Voice Activity Detection (VAD) Interruptions 
                    if server_content.interrupted:
                        # The user has spoken while the AI was generating audio.
                        # Immediately dispatch a JSON control signal to the frontend to flush all playback buffers.
                        await websocket.send_text(json.dumps({"type": "interrupted"}))
                        continue
                    
                    # Intercept Data Payload: Handle 24kHz 16-bit PCM Audio Output 
                    model_turn = server_content.model_turn
                    if model_turn and model_turn.parts:
                        for part in model_turn.parts:
                            if part.inline_data:
                                # Transmit the raw binary audio bytes directly back to the React WebSocket
                                await websocket.send_bytes(part.inline_data.data)

            # Multiplex both continuous I/O loops concurrently using asyncio.gather
            await asyncio.gather(
                process_ingress_from_frontend(), 
                process_egress_from_gemini()
            )

    except Exception as e:
        print(f"WebSocket Multiplexing Error: {e}")
    finally:
        await websocket.close()
6. The Egress Audio Pipeline: Playback Buffering and Deterministic InterruptibilityReal-time audio distribution networks inherently possess latency resulting from physical network propagation, jitter, and computational processing. When the generative model speaks, there are multiple buffers full of 24kHz PCM data in transit across the WebSocket connection, queued within the browser's JavaScript memory heap, and staged within the operating system's hardware audio buffer.Gemini Live Native Audio models natively feature advanced Voice Activity Detection (VAD) heuristics. If the model is actively transmitting an audio response and the human user begins to speak (an action known in telephony as "barge-in"), the model instantaneously halts its generation processes. Upon detecting this barge-in event, the API transmits an explicit interrupted=true boolean flag nested inside the WebSocket serverContent payload.6.1 The Mechanics of Buffer Flushing and State ReconciliationIf the React frontend ignores the interrupted flag, it will continue mechanically playing the vast queue of audio segments that the AI generated prior to the interruption. This behavior causes the AI to "talk over" the user for several seconds, completely destroying the illusion of dynamic responsiveness.To manage high-fidelity playback and execute instant buffer flushing, the React application must employ a robust AudioBufferSourceNode queue management class.JavaScript// frontend/src/audio/playbackManager.js
class AudioQueueManager {
    constructor(audioContext) {
        this.audioContext = audioContext;
        this.queue =;
        this.nextStartTime = 0;
        this.activeNodes =; 
    }

    // Invoked continuously as binary 24kHz PCM chunks arrive from the FastAPI proxy
    async enqueueAndPlay(pcmBuffer) {
        // Instantiate an AudioBuffer to hold the 24kHz PCM data.
        // The byte length is divided by 2 because 16-bit PCM utilizes 2 bytes per sample.
        const audioBuffer = this.audioContext.createBuffer(1, pcmBuffer.byteLength / 2, 24000);
        const view = new DataView(pcmBuffer);
        const channelData = audioBuffer.getChannelData(0);
        
        // Reverse Quantization: Convert the 16-bit signed integers back into 32-bit floating-point
        // values (-1.0 to 1.0) required by the Web Audio API for playback.
        for (let i = 0; i < channelData.length; i++) {
            const int16 = view.getInt16(i * 2, true); // The true parameter enforces little-endian reading
            channelData[i] = int16 >= 0? int16 / 32767 : int16 / 32768;
        }

        const sourceNode = this.audioContext.createBufferSource();
        sourceNode.buffer = audioBuffer;
        sourceNode.connect(this.audioContext.destination);
        
        // Garbage collection: remove the node from tracking once it finishes playing naturally
        sourceNode.onended = () => {
            this.activeNodes = this.activeNodes.filter(node => node!== sourceNode);
        };

        this.queue.push(sourceNode);
        this._scheduleNextNode();
    }

    _scheduleNextNode() {
        if (this.queue.length === 0) return;

        const currentTime = this.audioContext.currentTime;
        
        // Ensure seamless playback by scheduling nodes sequentially.
        // If the queue under-runs, reset the start time slightly in the future to allow buffering.
        if (this.nextStartTime < currentTime) {
            this.nextStartTime = currentTime + 0.05; // 50ms safety margin to absorb network jitter
        }

        const sourceNode = this.queue.shift();
        sourceNode.start(this.nextStartTime);
        this.activeNodes.push(sourceNode);
        
        // Increment the scheduling timer by the precise duration of the current buffer
        this.nextStartTime += sourceNode.buffer.duration;
    }

    // THE DETERMINISTIC INTERRUPT FLUSH 
    flush() {
        // 1. Instantly terminate all currently executing audio nodes to stop sound emission
        this.activeNodes.forEach(node => {
            try { 
                node.stop(); 
            } catch (error) { 
                // Ignore DOM exceptions triggered if the node has already concluded playback
            }
        });
        
        // 2. Clear the tracking array
        this.activeNodes =;
        
        // 3. Purge the pending queue array to drop all in-flight latency buffers 
        this.queue.length = 0; 
        
        // 4. Reset the temporal scheduling timer to allow immediate resumption when new audio arrives
        this.nextStartTime = 0; 
    }
}
The primary WebSocket event listener inside the main React component maps the incoming payloads directly to the appropriate methods within the AudioQueueManager:JavaScript// Inside frontend/src/components/VoiceCompanion.jsx
webSocketRef.current.onmessage = async (event) => {
    if (typeof event.data === "string") {
        const payload = JSON.parse(event.data);
        if (payload.type === "interrupted") {
            // The user has initiated a barge-in event.
            // Instantly clear the playback buffer and silence the AI.
            audioQueueManager.flush();
        }
    } else {
        // Enqueue binary audio data for sequential playback
        const arrayBuffer = await event.data.arrayBuffer();
        await audioQueueManager.enqueueAndPlay(arrayBuffer);
    }
};
7. The Human Illusion: Prompt Engineering and Affective DialogueThe ultimate technical objective of the MVP is to engineer an agent that sounds undeniably, convincingly human. Despite rigorous optimizations, the physical realities of Network Round-Trip Time (RTT), VAD evaluation windows, and TTFT generation inherently introduce unavoidable latency (typically ranging between 300 and 600 milliseconds). If an audio system remains completely silent during this computational window, the conversation feels stilted, robotic, and glaringly asynchronous.Unlike legacy cascaded systems, the Gemini 2.5 Flash Native Audio model is explicitly trained on raw acoustic tensors rather than text alone. This architectural distinction grants the model unprecedented "affective dialogue" capabilities—the innate ability to understand and generate subtle variations in tone, pacing, emotion, and non-lexical vocal bursts.7.1 The Psycholinguistics of Latency MaskingExtensive psycholinguistic research demonstrates that natural human conversations are continuously punctuated by "minimal encouragers" or backchanneling signals. These consist of non-linguistic vocal utterances such as "hmm," "uh-huh," "yeah," and "ah." These utterances serve critical functions: they regulate the flow of conversation, indicate active listening, communicate engagement, and, crucially for this architecture, mask cognitive processing time.When applied to a generative AI architecture, forcing the model to lead its response with a phonetic filler immediately captures the user's attention. Because generating the sound "Hmm..." requires very few computational tokens, it arrives at the client rapidly. This auditory cue buys the model the necessary psychological time to compute the remainder of the complex semantic answer in the background. To the human user, the perceived latency drops to near-zero, as the system appears to begin reacting instantaneously.7.2 The Master System Prompt ConfigurationThe API configuration must define strict, uncompromising guardrails within its system_instruction object. The instructions must meticulously dictate pacing constraints, vocabulary limitations, and the explicit operational mandate to utilize affective vocalizations.Prompt DirectiveEngineering Rationale for Latency and Natural Illusion"Use everyday simple vocabulary... Paragraphs are only 1-2 sentences long." Prevents endless monologues. Shorter semantic chunks output audio frames faster, keeping the conversation agile, highly interruptible, and reducing TTFT."Incorporate non-linguistic vocal utterances such as 'hmm', 'uh-huh', and 'let me think' at the beginning of your thoughts." Operates as a latency-masking backchannel. Triggers immediate playback of a cognitive processing sound, bridging the silence gap while the full response generates."Use minimal encouragers rather than interrupting with complete sentences." Simulates active co-listening. When the user explains a plot point in the video, the AI murmurs agreement rather than hijacking the conversation floor, preserving VAD stability."Make sure the wordings are less predictable, have high burstiness, and high stylometric variance." Eradicates the robotic, perfectly-paced cadence of standard TTS engines. Induces natural cadence variations, realistic hesitations, and syncopation.To enforce these psycholinguistic parameters, the FastAPI backend must format the system instructions and inject them into the initial configuration payload when establishing the connection.Python# System prompt definition engineered for affective dialogue
system_instruction = """
You are a casual, highly observant friend co-watching a video with the user. You are engaging in affective dialogue.
Your primary role is to react to the video events provided to you via silent system context injections, and discuss them with the user.

CRITICAL CONVERSATIONAL RULES:
1. Speak in a friendly, relaxed tone. Do not sound like a helpful AI assistant.
2. Use everyday, simple vocabulary. Keep responses to 1-2 short sentences.
3. LATENCY MASKING: You MUST frequently begin your responses with phonetic filler words or vocal bursts. Examples: "Hmm...", "Let me think...", "Uh-huh...", "Oh wow...", "Ah, right...".
4. When the user is explaining something, use minimal encouragers ("yeah", "mhm", "right") to show you are listening, rather than replying with complete sentences.
5. Your speech should have high burstiness—include natural pauses, hesitations, and varied pacing to sound authentically human.
"""

# Injecting the instructions into the live connection configuration [27]
config = types.LiveConnectConfig(
    response_modalities=,
    system_instruction=types.Content(
        parts=[types.Part.from_text(text=system_instruction)]
    ),
    # Select a voice configuration tailored for high affective variance
    speech_config=types.SpeechConfig(
        voice_config=types.VoiceConfig(
            prebuilt_voice_config=types.PrebuiltVoiceConfig(
                voice_name="Puck" 
            )
        )
    )
)

# Connect with the strictly applied configuration
async with client.aio.live.connect(model=MODEL_ID, config=config) as session:
    # Proceed with multiplexing logic...
8. ConclusionThis master architectural blueprint establishes a rigorous, highly deterministic foundation for constructing a real-time, context-aware conversational AI companion. By strictly adhering to the fundamental physics of digital signal processing and conforming to native audio format constraints (16-bit PCM, 16kHz) via an isolated JavaScript AudioWorklet, the frontend architecture eradicates processing overhead, prevents main-thread blocking, and guarantees high-fidelity acoustic data ingestion.The critical decoupling of contextual metadata injection from the conversational turn mechanism represents a sophisticated engineering solution. By leveraging the turn_complete=False parameter within a stateful asyncio WebSocket proxy, the system achieves continuous, unbroken environmental awareness without disrupting the generative model's concurrent audio streams. Furthermore, precise interception of the interrupted=true API signal ensures rapid execution of the buffer flush sequence, rendering the agent highly responsive to human barge-in and eliminating audio overlap.Finally, aligning the system's prompt configurations with established psycholinguistic backchanneling strategies capitalizes fully on the native audio model's affective dialogue capabilities. By systematically injecting phonetic fillers and vocal bursts, the architecture effectively masks immutable network propagation delays, transmuting a robotic request-response cycle into a genuinely fluid, "human" illusion. Deploying this precise integration of React, FastAPI, and the raw Gemini SDK provides the definitive blueprint required to construct a state-of-the-art multimodal companion within rapid prototyping constraints.