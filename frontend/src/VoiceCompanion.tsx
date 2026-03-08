import { useRef, useEffect, useState, useCallback } from 'react';
import rickMortyLorebook from './lorebook.json';
import supernaturalLorebook from './lorebook_supernatural.json';
import strangerThingsLorebook from './lorebook_stranger_things.json';

// ---------------------------------------------------------------------------
// Lorebook types & show configuration
// ---------------------------------------------------------------------------
interface LorebookEntry {
  start: number;
  end: number;
  ai_context: string;
  subtitle_text: string;
  audio_src?: string;
}

interface ShowConfig {
  videoSrc: string;
  lorebook: LorebookEntry[];
  title: string;
  episode: string;
  timeOffset: number;
  fakeDuration: number;
  defaultSubtitles?: boolean; // true = start in subtitles mode (no auto-pause)
}

const SHOW_MAP: Record<string, ShowConfig> = {
  'rick-and-morty': { videoSrc: '/rick_morty.mp4', lorebook: rickMortyLorebook, title: 'Rick and Morty', episode: 'S5 : E9', timeOffset: 2505, fakeDuration: 2786 },
  'stranger-things': { videoSrc: '/Stranger_Things.mp4', lorebook: strangerThingsLorebook, title: 'Stranger Things', episode: 'S4 : E1', timeOffset: 1800, fakeDuration: 3060, defaultSubtitles: true },
  'supernatural': { videoSrc: '/Supernatural.mp4', lorebook: supernaturalLorebook, title: 'Supernatural', episode: 'S1 : E1', timeOffset: 1500, fakeDuration: 2640, defaultSubtitles: true },
};

const DEFAULT_CONFIG: ShowConfig = { videoSrc: '/rick_morty.mp4', lorebook: rickMortyLorebook, title: 'Demo', episode: '', timeOffset: 2505, fakeDuration: 2786 };

// ---------------------------------------------------------------------------
// AudioQueueManager — Smooth 24kHz PCM playback with deterministic flush
// ---------------------------------------------------------------------------
class AudioQueueManager {
  private ctx: AudioContext;
  private queue: AudioBufferSourceNode[] = [];
  private activeNodes: AudioBufferSourceNode[] = [];
  private nextStartTime = 0;

  constructor(ctx: AudioContext) {
    this.ctx = ctx;
  }

  async enqueueAndPlay(pcmBuffer: ArrayBuffer) {
    const sampleCount = pcmBuffer.byteLength / 2;
    const audioBuffer = this.ctx.createBuffer(1, sampleCount, 24000);
    const view = new DataView(pcmBuffer);
    const channelData = audioBuffer.getChannelData(0);

    for (let i = 0; i < channelData.length; i++) {
      const int16 = view.getInt16(i * 2, true);
      channelData[i] = int16 >= 0 ? int16 / 32767 : int16 / 32768;
    }

    const sourceNode = this.ctx.createBufferSource();
    sourceNode.buffer = audioBuffer;
    sourceNode.connect(this.ctx.destination);

    sourceNode.onended = () => {
      this.activeNodes = this.activeNodes.filter((n) => n !== sourceNode);
    };

    this.queue.push(sourceNode);
    this.scheduleNext();
  }

  private scheduleNext() {
    if (this.queue.length === 0) return;
    const now = this.ctx.currentTime;
    if (this.nextStartTime < now) {
      this.nextStartTime = now + 0.05;
    }
    const node = this.queue.shift()!;
    node.start(this.nextStartTime);
    this.activeNodes.push(node);
    this.nextStartTime += node.buffer!.duration;
  }

  flush() {
    this.activeNodes.forEach((n) => {
      try { n.stop(); } catch (_) { /* already ended */ }
    });
    this.activeNodes = [];
    this.queue.length = 0;
    this.nextStartTime = 0;
  }
}

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------
function formatTime(seconds: number): string {
  const m = Math.floor(seconds / 60);
  const s = Math.floor(seconds % 60);
  return `${m}:${s.toString().padStart(2, '0')}`;
}

function timestamp(): string {
  const d = new Date();
  return `${d.getHours().toString().padStart(2, '0')}:${d.getMinutes().toString().padStart(2, '0')}:${d.getSeconds().toString().padStart(2, '0')}`;
}

// ---------------------------------------------------------------------------
// Props
// ---------------------------------------------------------------------------
interface VoiceCompanionProps {
  showId?: string | null;
  onBack?: () => void;
  isAgentActive: boolean;
  setIsAgentActive: React.Dispatch<React.SetStateAction<boolean>>;
}

// ---------------------------------------------------------------------------
// VoiceCompanion Component
// ---------------------------------------------------------------------------
export default function VoiceCompanion({ showId, onBack, isAgentActive, setIsAgentActive }: VoiceCompanionProps) {
  const videoRef = useRef<HTMLVideoElement>(null);
  const wsRef = useRef<WebSocket | null>(null);
  const rafRef = useRef<number>(0);
  const lorebookIndexRef = useRef(0);

  // Resolve show config from showId
  const config = (showId && SHOW_MAP[showId]) || DEFAULT_CONFIG;
  const activeLorebook = config.lorebook;
  const activeVideoSrc = config.videoSrc;

  // Audio capture refs (lazily initialized on first PTT press)
  const captureCtxRef = useRef<AudioContext | null>(null);
  const workletNodeRef = useRef<AudioWorkletNode | null>(null);
  const mediaStreamRef = useRef<MediaStream | null>(null);

  // Playback manager ref (lazily initialized on first binary message)
  const playbackCtxRef = useRef<AudioContext | null>(null);
  const queueManagerRef = useRef<AudioQueueManager | null>(null);

  const [isTalking, setIsTalking] = useState(false);

  // ─── App Mode State Machine ───
  type AppMode = 'PASSIVE' | 'INTERACTIVE' | 'ANALYSIS' | 'CREATIVE';
  const [appMode, setAppMode] = useState<AppMode>('PASSIVE');
  const appModeRef = useRef(appMode);
  useEffect(() => { appModeRef.current = appMode; }, [appMode]);

  // Pre-cached cue audio ref
  const cueAudioRef = useRef<HTMLAudioElement | null>(null);

  // Controls whether PASSIVE mode pauses video + plays cues.
  const pauseOnCueRef = useRef(true);

  // ─── Video player states ───
  const [isPlaying, setIsPlaying] = useState(false);
  const [progress, setProgress] = useState(0);
  const [displayTime, setDisplayTime] = useState(0);
  const [realDuration, setRealDuration] = useState(0);
  const [volume] = useState(1);
  const [isMuted, setIsMuted] = useState(false);

  // Derived fake display values
  const totalDisplay = config.fakeDuration || realDuration;

  // ─── UI Tool Reaction States ───
  const [showSubtitles, setShowSubtitles] = useState(false);
  const [subtitleText, setSubtitleText] = useState('');
  const [showPostWatch, setShowPostWatch] = useState(false);
  const [postWatchData, setPostWatchData] = useState<{ title: string; points: string[] } | null>(null);
  const [showCrosshair, setShowCrosshair] = useState(false);

  // ─── Generated Image Overlay ───
  const [generatedImage, setGeneratedImage] = useState<{ src: string; mime: string } | null>(null);

  // ─── Swarm Terminal ───
  const [terminalLogs, setTerminalLogs] = useState<string[]>([
    `[${timestamp()}] SYSTEM    Swarm Terminal v0.1 initialized`,
    `[${timestamp()}] SYSTEM    Waiting for Agent Ignition...`,
  ]);
  const terminalRef = useRef<HTMLDivElement>(null);

  const addLog = useCallback((msg: string) => {
    setTerminalLogs(prev => [...prev, `[${timestamp()}] ${msg}`]);
  }, []);

  // Auto-scroll terminal
  useEffect(() => {
    if (terminalRef.current) {
      terminalRef.current.scrollTop = terminalRef.current.scrollHeight;
    }
  }, [terminalLogs]);

  // ------ helpers ------
  const getPlaybackManager = useCallback(() => {
    if (!queueManagerRef.current) {
      const ctx = new AudioContext({ sampleRate: 24000 });
      playbackCtxRef.current = ctx;
      queueManagerRef.current = new AudioQueueManager(ctx);
    }
    return queueManagerRef.current;
  }, []);

  // ------ Video control helpers ------
  const togglePlay = useCallback(() => {
    const video = videoRef.current;
    if (!video) return;
    if (video.paused) {
      video.play();
    } else {
      video.pause();
    }
  }, []);

  const skip = useCallback((seconds: number) => {
    const video = videoRef.current;
    if (!video) return;
    video.currentTime = Math.max(0, Math.min(video.duration, video.currentTime + seconds));
  }, []);

  const handleSeek = useCallback((e: React.MouseEvent<HTMLDivElement>) => {
    const video = videoRef.current;
    if (!video || !totalDisplay) return;
    e.stopPropagation();
    const rect = e.currentTarget.getBoundingClientRect();
    const pct = (e.clientX - rect.left) / rect.width;
    const fakeTime = pct * totalDisplay;
    const realTime = fakeTime - config.timeOffset;
    video.currentTime = Math.max(0, Math.min(video.duration, realTime));
  }, [totalDisplay, config.timeOffset]);

  const toggleMute = useCallback(() => {
    const video = videoRef.current;
    if (!video) return;
    video.muted = !video.muted;
    setIsMuted(video.muted);
  }, []);

  const handleFullscreen = useCallback(() => {
    const container = videoRef.current?.parentElement;
    if (!container) return;
    if (document.fullscreenElement) {
      document.exitFullscreen();
    } else {
      container.requestFullscreen();
    }
  }, []);

  // ------ Click-to-play/pause + Lanturn ------
  const handleAreaClick = useCallback(
    (e: React.MouseEvent<HTMLDivElement>) => {
      if (e.shiftKey || showCrosshair) {
        const video = videoRef.current;
        if (!video || wsRef.current?.readyState !== WebSocket.OPEN) return;

        const rect = video.getBoundingClientRect();
        const x = (e.clientX - rect.left) / rect.width;
        const y = (e.clientY - rect.top) / rect.height;

        const canvas = document.createElement('canvas');
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        const ctx = canvas.getContext('2d')!;
        ctx.drawImage(video, 0, 0);
        const dataUrl = canvas.toDataURL('image/jpeg', 0.8);
        const base64 = dataUrl.split(',')[1];

        wsRef.current.send(
          JSON.stringify({
            type: 'vision_frame',
            data: base64,
            coordinates: { x: Math.round(x * 1000) / 1000, y: Math.round(y * 1000) / 1000 },
          }),
        );

        if (showCrosshair) setShowCrosshair(false);
        return;
      }

      togglePlay();
    },
    [showCrosshair, togglePlay],
  );

  // ------ Agent Ignition: Single persistent WebSocket ------
  useEffect(() => {
    if (!isAgentActive) {
      // Teardown when agent is deactivated
      if (wsRef.current) {
        wsRef.current.close();
        wsRef.current = null;
      }
      if (queueManagerRef.current) {
        queueManagerRef.current.flush();
        queueManagerRef.current = null;
      }
      if (playbackCtxRef.current) {
        playbackCtxRef.current.close();
        playbackCtxRef.current = null;
      }
      if (captureCtxRef.current) {
        captureCtxRef.current.close();
        captureCtxRef.current = null;
      }
      if (mediaStreamRef.current) {
        mediaStreamRef.current.getTracks().forEach(t => t.stop());
        mediaStreamRef.current = null;
      }
      workletNodeRef.current = null;
      if (cueAudioRef.current) { cueAudioRef.current.pause(); cueAudioRef.current = null; }
      return;
    }

    // Connect when agent is activated
    addLog('IGNITION  Agent activated — connecting to Gemini Live...');
    const ws = new WebSocket('ws://localhost:8000/ws/companion');
    ws.binaryType = 'arraybuffer';
    wsRef.current = ws;

    ws.onopen = () => {
      addLog('CONNECT   WebSocket connected to ws://localhost:8000');
      addLog(`MODE      Current mode: ${appModeRef.current}`);
    };
    ws.onclose = () => {
      addLog('DISCONNECT WebSocket closed');
    };

    ws.onmessage = async (event: MessageEvent) => {
      if (typeof event.data === 'string') {
        const payload = JSON.parse(event.data);

        if (payload.type === 'interrupted') {
          getPlaybackManager().flush();
          addLog('INTERRUPT  Barge-in detected — flushing audio');
        }

        if (payload.type === 'ui_preference') {
          addLog(`TOOL      ui_preference: ${payload.element} = ${payload.enabled}`);

          if (payload.element === 'subtitles' && payload.enabled === true) {
            // Switch to subtitles-only: stop auto-pausing, kill active cue/TTS
            pauseOnCueRef.current = false;
            if (cueAudioRef.current) { cueAudioRef.current.pause(); cueAudioRef.current = null; }
            window.speechSynthesis.cancel();
            setShowSubtitles(true);
            getPlaybackManager().flush();
            videoRef.current?.play();
            addLog('MODE      Subtitles ON — auto-pause disabled');
          } else if (payload.element === 'subtitles' && payload.enabled === false) {
            // Switch back to pause-and-explain mode
            pauseOnCueRef.current = true;
            setShowSubtitles(false);
            setSubtitleText('');
            addLog('MODE      Auto-pause & explain re-enabled');
          }
        }

        if (payload.type === 'post_watch_breakdown') {
          addLog('TOOL      trigger_post_watch_breakdown');
          setShowPostWatch(true);
          setPostWatchData({
            title: payload.title || 'Post-Watch Theory Dashboard',
            points: payload.points || [
              'The house symbolizes the suburban trap of conformity',
              'The starling imagery foreshadows the ending from scene one',
              'Director Lorcan Finnegan confirmed the maze represents parenthood',
              'The child\'s rapid aging mirrors real-world caregiver burnout',
            ],
          });
        }

        if (payload.type === 'request_mouse_point') {
          addLog('TOOL      request_mouse_point — click-to-capture enabled');
          setShowCrosshair(true);
        }

        if (payload.type === 'script_result') {
          addLog(`SCRIPT    Result: ${payload.text?.slice(0, 80)}`);
          // Hardcoded TTS readback of script output
          window.speechSynthesis.cancel();
          const utterance = new SpeechSynthesisUtterance(
            `Here are the results: ${payload.text}`
          );
          utterance.rate = 1.1;
          window.speechSynthesis.speak(utterance);
        }

        if (payload.type === 'generated_image') {
          addLog('IMAGE     Generated image received');
          const mime = payload.mime_type || 'image/png';
          const src = `data:${mime};base64,${payload.image_base64}`;
          setGeneratedImage({ src, mime });
        }

        if (payload.type === 'agent_finished_speaking') {
          addLog('AGENT     Finished speaking');
          if (appModeRef.current === 'PASSIVE') {
            videoRef.current?.play();
          }
        }

        if (payload.type === 'terminal_log') {
          addLog(payload.message);
        }
      } else {
        await getPlaybackManager().enqueueAndPlay(event.data as ArrayBuffer);
      }
    };

    return () => {
      ws.close();
      wsRef.current = null;
    };
  }, [isAgentActive, getPlaybackManager, addLog]);

  // ------ Reset lorebook index + apply per-show defaults when show changes ------
  useEffect(() => {
    lorebookIndexRef.current = 0;
    setSubtitleText('');
    if (config.defaultSubtitles) {
      pauseOnCueRef.current = false;
      setShowSubtitles(true);
    } else {
      pauseOnCueRef.current = true;
      setShowSubtitles(false);
    }
  }, [showId, config.defaultSubtitles]);

  // ------ Auto-play on mount / show change ------
  useEffect(() => {
    const video = videoRef.current;
    if (!video) return;
    video.load();
    const playOnReady = () => {
      video.play().catch(() => {});
    };
    video.addEventListener('canplay', playOnReady, { once: true });
    return () => video.removeEventListener('canplay', playOnReady);
  }, [activeVideoSrc]);

  // ------ Sync video state (play/pause, duration) ------
  useEffect(() => {
    const video = videoRef.current;
    if (!video) return;
    const onPlay = () => setIsPlaying(true);
    const onPause = () => setIsPlaying(false);
    const onDuration = () => setRealDuration(video.duration || 0);
    video.addEventListener('play', onPlay);
    video.addEventListener('pause', onPause);
    video.addEventListener('loadedmetadata', onDuration);
    video.addEventListener('durationchange', onDuration);
    return () => {
      video.removeEventListener('play', onPlay);
      video.removeEventListener('pause', onPause);
      video.removeEventListener('loadedmetadata', onDuration);
      video.removeEventListener('durationchange', onDuration);
    };
  }, []);

  // ------ requestAnimationFrame sync loop (lorebook + progress) ------
  useEffect(() => {
    const syncLoop = () => {
      const video = videoRef.current;
      if (video && video.duration) {
        const fakeTime = config.timeOffset + video.currentTime;
        const fakeDur = config.fakeDuration || video.duration;
        setProgress(fakeTime / fakeDur);
        setDisplayTime(fakeTime);
      }

      if (!video || activeLorebook.length === 0) {
        rafRef.current = requestAnimationFrame(syncLoop);
        return;
      }

      const time = video.currentTime;
      const idx = lorebookIndexRef.current;
      const segment = activeLorebook[idx];

      if (segment && time >= segment.start && time <= segment.end) {
        // Still inside current segment — update subtitle if in subtitles mode
        if (showSubtitles) {
          setSubtitleText(segment.subtitle_text);
        }
      } else {
        // Boundary crossed — find new segment
        const newIdx = activeLorebook.findIndex(
          (e) => time >= e.start && time <= e.end,
        );

        if (newIdx !== -1 && newIdx !== idx) {
          lorebookIndexRef.current = newIdx;
          const entry = activeLorebook[newIdx];

          if (isAgentActive && wsRef.current?.readyState === WebSocket.OPEN) {
            // Send context to backend (logged but not forwarded to Gemini)
            wsRef.current.send(
              JSON.stringify({ type: 'context_update', text: entry.ai_context }),
            );

            if (appModeRef.current === 'PASSIVE' && pauseOnCueRef.current && entry.audio_src) {
              // Auto-explain: pause video, play pre-cached WAV
              video.pause();
              setSubtitleText('');
              const audio = new Audio(entry.audio_src);
              cueAudioRef.current = audio;
              audio.onended = () => {
                cueAudioRef.current = null;
                if (appModeRef.current === 'PASSIVE') videoRef.current?.play();
              };
              audio.play().catch(() => {
                // Audio file missing — fall back to browser TTS while backend generates it
                cueAudioRef.current = null;
                addLog('WARN      Audio not cached — browser TTS fallback + generating Puck WAV');
                const utterance = new SpeechSynthesisUtterance(entry.ai_context);
                utterance.onend = () => {
                  if (appModeRef.current === 'PASSIVE') videoRef.current?.play();
                };
                window.speechSynthesis.speak(utterance);
                // Request backend to generate Puck-voice WAV for next time
                if (wsRef.current?.readyState === WebSocket.OPEN) {
                  wsRef.current.send(JSON.stringify({
                    type: 'generate_cue_audio',
                    text: entry.ai_context,
                    audio_src: entry.audio_src,
                  }));
                }
              });
              addLog(`EXPLAIN   Auto-pause @ ${formatTime(config.timeOffset + time)}`);
            } else {
              // Subtitles / non-pause mode: keep playing, show subtitle
              setSubtitleText(entry.subtitle_text);
              addLog(`CONTEXT   Silent inject @ ${formatTime(config.timeOffset + time)}`);
            }
          }
        }
      }

      rafRef.current = requestAnimationFrame(syncLoop);
    };

    rafRef.current = requestAnimationFrame(syncLoop);
    return () => cancelAnimationFrame(rafRef.current);
  }, [activeLorebook, config.timeOffset, config.fakeDuration, isAgentActive, addLog]);

  // ------ Spacebar Push-To-Talk ------
  const isTalkingRef = useRef(false);

  const startTalking = useCallback(async () => {
    if (!isAgentActive) return;
    if (isTalkingRef.current) return; // already talking, ignore

    isTalkingRef.current = true;
    setIsTalking(true);
    setAppMode('INTERACTIVE');
    // Kill any active cue or TTS fallback on barge-in
    if (cueAudioRef.current) { cueAudioRef.current.pause(); cueAudioRef.current = null; }
    window.speechSynthesis.cancel();
    // Flush any Gemini audio still playing
    if (queueManagerRef.current) queueManagerRef.current.flush();
    if (videoRef.current && !videoRef.current.paused) {
      videoRef.current.pause();
    }
    addLog('MIC       Push-to-talk START');

    // Auto-capture current video frame so the AI can "see" what's on screen
    if (videoRef.current && wsRef.current?.readyState === WebSocket.OPEN) {
      const video = videoRef.current;
      const canvas = document.createElement('canvas');
      canvas.width = video.videoWidth;
      canvas.height = video.videoHeight;
      const ctx2d = canvas.getContext('2d');
      if (ctx2d) {
        ctx2d.drawImage(video, 0, 0);
        const dataUrl = canvas.toDataURL('image/jpeg', 0.8);
        const b64 = dataUrl.split(',')[1];
        wsRef.current.send(JSON.stringify({ type: 'vision_frame', data: b64 }));
        addLog('VISION    Auto-captured frame on PTT');
      }
    }

    // Send activityStart
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ type: 'activityStart' }));
    }

    // Set up mic capture (only once, reused across turns)
    if (!captureCtxRef.current) {
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: {
          channelCount: 1,
          echoCancellation: true,
          noiseSuppression: true,
          autoGainControl: true,
          sampleRate: 16000,
        },
      });
      mediaStreamRef.current = stream;

      const ctx = new AudioContext({ sampleRate: 16000, latencyHint: 'interactive' });
      captureCtxRef.current = ctx;

      await ctx.audioWorklet.addModule('/pcm-processor.js');
      const worklet = new AudioWorkletNode(ctx, 'pcm-processor');
      workletNodeRef.current = worklet;

      worklet.port.onmessage = (ev: MessageEvent) => {
        if (wsRef.current?.readyState === WebSocket.OPEN) {
          wsRef.current.send(ev.data as ArrayBuffer);
        }
      };

      const source = ctx.createMediaStreamSource(stream);
      source.connect(worklet);
      worklet.connect(ctx.destination);
    }

    if (captureCtxRef.current.state === 'suspended') {
      await captureCtxRef.current.resume();
    }
  }, [isAgentActive, addLog]);

  const stopTalking = useCallback(() => {
    if (!isTalkingRef.current) return;
    isTalkingRef.current = false;
    setIsTalking(false);
    setAppMode('PASSIVE');
    addLog('MIC       Push-to-talk STOP');

    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ type: 'activityEnd' }));
    }

    captureCtxRef.current?.suspend();
  }, [addLog]);

  // Refs for spacebar handler (avoids stale closure)
  const startTalkingRef = useRef(startTalking);
  const stopTalkingRef = useRef(stopTalking);
  useEffect(() => { startTalkingRef.current = startTalking; }, [startTalking]);
  useEffect(() => { stopTalkingRef.current = stopTalking; }, [stopTalking]);

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.code === 'Space') {
        e.preventDefault();
        if (!e.repeat) {
          startTalkingRef.current();
        }
      }
    };
    const onKeyUp = (e: KeyboardEvent) => {
      if (e.code === 'Space') {
        e.preventDefault();
        stopTalkingRef.current();
      }
    };
    window.addEventListener('keydown', onKeyDown);
    window.addEventListener('keyup', onKeyUp);
    return () => {
      window.removeEventListener('keydown', onKeyDown);
      window.removeEventListener('keyup', onKeyUp);
    };
  }, []);

  // ------ Render ------
  const videoContainerClasses = showPostWatch
    ? 'w-full lg:w-1/2 transition-all duration-500'
    : 'w-full transition-all duration-500';

  return (
    <div className="w-full h-full bg-black">
      <div className="flex h-full">
        {/* ─── Video Player ─── */}
        <div className={videoContainerClasses + ' h-full'}>
          <div className={`relative w-full h-full bg-black group ${showCrosshair ? 'cursor-crosshair' : ''}`}>
            <video
              ref={videoRef}
              key={activeVideoSrc}
              src={activeVideoSrc}
              className="w-full h-full object-contain"
            />

            {/* ─── Click catcher — play/pause + Lanturn ─── */}
            <div className="absolute inset-0 z-10" onClick={handleAreaClick} />

            {/* ─── Talking indicator — red border pulse ─── */}
            {isTalking && (
              <div className="absolute inset-0 border-2 border-red-500 rounded-sm pointer-events-none z-30 animate-pulse" />
            )}

            {/* ─── Netflix Controls Overlay ─── */}
            <div className="absolute inset-0 z-20 opacity-0 group-hover:opacity-100 transition-opacity duration-300 pointer-events-none flex flex-col justify-between">
              {/* Top bar */}
              <div className="pointer-events-auto flex items-center justify-between px-5 pt-4 bg-gradient-to-b from-black/60 to-transparent pb-8">
                {onBack && (
                  <button onClick={onBack} className="text-white hover:text-gray-300 transition">
                    <svg className="w-7 h-7" fill="none" stroke="currentColor" strokeWidth={2.5} viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" d="M15 19l-7-7 7-7" />
                    </svg>
                  </button>
                )}

                {/* ─── Agent Profile Toggle ─── */}
                <button
                  onClick={() => {
                    setIsAgentActive(prev => {
                      const next = !prev;
                      addLog(next ? 'IGNITION  Agent ACTIVATED' : 'SHUTDOWN  Agent DEACTIVATED');
                      return next;
                    });
                  }}
                  className="relative"
                >
                  <img
                    src="/thumnail/profile.jpg"
                    alt="Agent"
                    className={`w-9 h-9 rounded-full object-cover transition-all duration-300 ${
                      isAgentActive
                        ? 'ring-2 ring-red-600 shadow-[0_0_15px_rgba(220,38,38,0.7)]'
                        : 'ring-1 ring-white/30 opacity-60 hover:opacity-100'
                    }`}
                  />
                  {isAgentActive && (
                    <span className="absolute -bottom-0.5 -right-0.5 w-3 h-3 bg-red-500 rounded-full border-2 border-black animate-pulse" />
                  )}
                </button>
              </div>

              {/* Bottom gradient zone */}
              <div className="pointer-events-auto bg-gradient-to-t from-black/80 via-black/40 to-transparent pt-20 px-5 pb-4">
                {/* Progress bar */}
                <div
                  className="w-full h-1 bg-white/30 rounded-full cursor-pointer group/bar relative mb-4 hover:h-1.5 transition-all"
                  onClick={handleSeek}
                >
                  <div
                    className="h-full bg-red-600 rounded-full relative"
                    style={{ width: `${progress * 100}%` }}
                  >
                    <div className="absolute right-0 top-1/2 -translate-y-1/2 w-3.5 h-3.5 bg-red-600 rounded-full opacity-0 group-hover/bar:opacity-100 transition-opacity" />
                  </div>
                </div>

                {/* Controls row */}
                <div className="flex items-center gap-2">
                  {/* Left controls */}
                  <div className="flex items-center gap-3">
                    <button onClick={togglePlay} className="text-white hover:text-gray-300 transition">
                      {isPlaying ? (
                        <svg className="w-8 h-8" fill="currentColor" viewBox="0 0 24 24">
                          <path d="M6 4h4v16H6V4zm8 0h4v16h-4V4z" />
                        </svg>
                      ) : (
                        <svg className="w-8 h-8" fill="currentColor" viewBox="0 0 24 24">
                          <path d="M8 5v14l11-7z" />
                        </svg>
                      )}
                    </button>

                    <button onClick={() => skip(-10)} className="text-white hover:text-gray-300 transition">
                      <svg className="w-7 h-7" fill="none" stroke="currentColor" strokeWidth={1.8} viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" d="M12.066 11.2a1 1 0 000 1.6l5.334 4A1 1 0 0019 16V8a1 1 0 00-1.6-.8l-5.334 4zM4.066 11.2a1 1 0 000 1.6l5.334 4A1 1 0 0011 16V8a1 1 0 00-1.6-.8l-5.334 4z" />
                      </svg>
                    </button>

                    <button onClick={() => skip(10)} className="text-white hover:text-gray-300 transition">
                      <svg className="w-7 h-7" fill="none" stroke="currentColor" strokeWidth={1.8} viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" d="M11.934 12.8a1 1 0 000-1.6L6.6 7.2A1 1 0 005 8v8a1 1 0 001.6.8l5.334-4zM19.934 12.8a1 1 0 000-1.6L14.6 7.2A1 1 0 0013 8v8a1 1 0 001.6.8l5.334-4z" />
                      </svg>
                    </button>

                    <button onClick={toggleMute} className="text-white hover:text-gray-300 transition">
                      {isMuted || volume === 0 ? (
                        <svg className="w-7 h-7" fill="none" stroke="currentColor" strokeWidth={1.8} viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" d="M5.586 15H4a1 1 0 01-1-1v-4a1 1 0 011-1h1.586l4.707-4.707A1 1 0 0112 5v14a1 1 0 01-1.707.707L5.586 15z" />
                          <path strokeLinecap="round" strokeLinejoin="round" d="M17 14l2-2m0 0l2-2m-2 2l-2-2m2 2l2 2" />
                        </svg>
                      ) : (
                        <svg className="w-7 h-7" fill="none" stroke="currentColor" strokeWidth={1.8} viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" d="M15.536 8.464a5 5 0 010 7.072M18.364 5.636a9 9 0 010 12.728M5.586 15H4a1 1 0 01-1-1v-4a1 1 0 011-1h1.586l4.707-4.707A1 1 0 0112 5v14a1 1 0 01-1.707.707L5.586 15z" />
                        </svg>
                      )}
                    </button>

                    <span className="text-white/70 text-sm ml-1 select-none">
                      {formatTime(displayTime)} / {formatTime(totalDisplay)}
                    </span>
                  </div>

                  {/* Center — Title block */}
                  <div className="flex-1 text-center">
                    <span className="text-white font-semibold text-base">
                      {config.title}
                    </span>
                    {config.episode && (
                      <span className="text-white/50 text-sm ml-2">{config.episode}</span>
                    )}
                  </div>

                  {/* Right controls */}
                  <div className="flex items-center gap-3">
                    <button className="text-white hover:text-gray-300 transition">
                      <svg className="w-6 h-6" fill="none" stroke="currentColor" strokeWidth={1.8} viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" d="M4 6h16M4 12h16M4 18h16" />
                      </svg>
                    </button>

                    <button
                      onClick={() => setShowSubtitles(!showSubtitles)}
                      className={`text-sm font-bold px-1.5 py-0.5 rounded border transition ${
                        showSubtitles
                          ? 'border-white text-white bg-white/20'
                          : 'border-white/40 text-white/40 hover:border-white hover:text-white'
                      }`}
                    >
                      CC
                    </button>

                    <button onClick={handleFullscreen} className="text-white hover:text-gray-300 transition">
                      <svg className="w-6 h-6" fill="none" stroke="currentColor" strokeWidth={1.8} viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" d="M4 8V4m0 0h4M4 4l5 5m11-1V4m0 0h-4m4 0l-5 5M4 16v4m0 0h4m-4 0l5-5m11 5v-4m0 4h-4m4 0l-5-5" />
                      </svg>
                    </button>
                  </div>
                </div>
              </div>
            </div>

            {/* ─── Subtitle Overlay ─── */}
            {showSubtitles && subtitleText && (
              <div className="absolute bottom-16 inset-x-0 flex justify-center pointer-events-none z-30">
                <p
                  className="text-white text-xl font-medium px-4 py-1 max-w-[85%] text-center leading-relaxed"
                  style={{ textShadow: '0 2px 8px rgba(0,0,0,0.9), 0 0 2px rgba(0,0,0,0.7)' }}
                >
                  {subtitleText}
                </p>
              </div>
            )}

            {/* ─── Crosshair Tooltip ─── */}
            {showCrosshair && (
              <div className="absolute top-4 left-1/2 -translate-x-1/2 bg-white/10 backdrop-blur-md text-white text-sm px-4 py-2 rounded-full border border-white/20 animate-pulse z-30">
                Click on an object to identify it
              </div>
            )}

            {/* ─── Generated Image Overlay ─── */}
            {generatedImage && (
              <div className="absolute inset-0 z-40 flex items-center justify-center bg-black/70 backdrop-blur-sm">
                <div className="relative max-w-[80%] max-h-[80%]">
                  <img
                    src={generatedImage.src}
                    alt="AI Generated"
                    className="max-w-full max-h-[70vh] object-contain rounded-lg shadow-2xl border border-white/10"
                  />
                  <button
                    onClick={() => setGeneratedImage(null)}
                    className="absolute -top-3 -right-3 w-8 h-8 bg-red-600 hover:bg-red-500 text-white rounded-full flex items-center justify-center text-lg font-bold shadow-lg transition"
                  >
                    &times;
                  </button>
                  <p className="text-center text-white/60 text-xs mt-2">AI Generated Image — Click X to dismiss</p>
                </div>
              </div>
            )}

            {/* ─── Swarm Terminal ─── */}
            {isAgentActive && (
              <div
                ref={terminalRef}
                className="absolute bottom-20 right-8 w-96 h-64 bg-black/80 font-mono text-green-400 text-xs overflow-y-auto p-4 rounded-lg border border-slate-700 z-50 backdrop-blur-sm"
              >
                <div className="flex items-center gap-2 mb-2 text-green-300/60 border-b border-slate-700/50 pb-2">
                  <span className="w-2 h-2 rounded-full bg-green-500 animate-pulse" />
                  <span>SWARM TERMINAL</span>
                  <span className="ml-auto text-[10px]">{appMode.toUpperCase()} MODE</span>
                </div>
                {terminalLogs.map((log, i) => (
                  <div key={i} className="leading-5 whitespace-pre-wrap">{log}</div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* ─── Post-Watch Theory Dashboard ─── */}
        {showPostWatch && postWatchData && (
          <div className="w-full lg:w-1/2 bg-slate-900/80 backdrop-blur-md rounded-lg border border-slate-700/50 p-6">
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-2xl font-bold text-white">{postWatchData.title}</h2>
              <button
                onClick={() => setShowPostWatch(false)}
                className="text-gray-400 hover:text-white transition"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" /></svg>
              </button>
            </div>

            <div className="space-y-4">
              {postWatchData.points.map((point, i) => (
                <div key={i} className="flex gap-3 items-start">
                  <span className="mt-1 flex-shrink-0 w-6 h-6 rounded-full bg-red-600/20 text-red-400 flex items-center justify-center text-xs font-bold">
                    {i + 1}
                  </span>
                  <p className="text-gray-300 leading-relaxed">{point}</p>
                </div>
              ))}
            </div>

            <div className="mt-8 pt-4 border-t border-slate-700/50">
              <p className="text-xs text-gray-500">
                Analysis generated by the Companion AI. Ask follow-up questions using the mic.
              </p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
