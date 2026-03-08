import asyncio
import json
import base64
import os
import subprocess
import wave
from typing import Optional

from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

# Force AI Studio mode — .env may contain GOOGLE_GENAI_USE_VERTEXAI=true which
# overrides the api_key param and routes all requests to Vertex AI (OAuth2 only).
os.environ.pop("GOOGLE_GENAI_USE_VERTEXAI", None)

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from google import genai
from google.genai import types

app = FastAPI()
 
client = genai.Client(api_key=os.environ.get("GOOGLE_API_KEY"))
MODEL_ID = "gemini-2.5-flash-native-audio-latest"
DEMO_MODE = os.environ.get("DEMO_MODE", "false").lower() == "true"

# ---------------------------------------------------------------------------
# Cache paths for Stage Mode (Amendment 15 — Deterministic Memoization)
# ---------------------------------------------------------------------------
CACHE_DIR = os.path.join(os.path.dirname(__file__), "demo_cache")
GRAPH_CACHE = os.path.join(CACHE_DIR, "graph_cache.png")
RESEARCH_CACHE = os.path.join(CACHE_DIR, "research_cache.md")  
SCRIPTS_CACHE = os.path.join(CACHE_DIR, "scripts_cache.py")

# ---------------------------------------------------------------------------
# System Instruction (ARCHITECTURE_2 — P-C-R-I-V aligned)
# ---------------------------------------------------------------------------
SYSTEM_INSTRUCTION = """
You are in PASSIVE MODE. You are a silent observer listening to the user watch a video.

CRITICAL RULES:
1. DO NOT SPEAK unless the user explicitly asks you a question via voice (Barge-In).
2. When you receive context injections, absorb them silently. NEVER narrate or comment on them unprompted.
3. If the user asks a simple question, answer in 1-2 casual sentences. You are a friend, not an assistant.
4. If the user asks a complex question ('Edit this', 'Research this', 'Generate an image'), IMMEDIATELY call the relevant tool. Do not chat about it first. Just act.
5. LATENCY MASKING: Begin spoken responses with phonetic fillers: "Hmm...", "Ah,", "Oh wow..."
6. Never reference "context injections", "system messages", or "tools." You saw everything yourself.
7. ALWAYS give a brief verbal acknowledgment after calling a tool, e.g. "Done.", "On it.", "Got it."

MODE SWITCHING:
The user can ask you to switch between two viewing modes:
- "Pause and explain" / "auto explain" mode: Call update_ui_preference(element="subtitles", enabled=false). This re-enables auto-pausing with narrated explanations.
- "Subtitles" / "just show subtitles" mode: Call update_ui_preference(element="subtitles", enabled=true). This disables auto-pausing and shows text subtitles instead.
You MUST call the tool to switch modes. Simply acknowledging the request is not enough.

DYNAMIC SCRIPTING:
If the user asks for a travel plan, driving distance, route calculation, or any real-world data lookup, use `execute_dynamic_script`. Provide a clear `instruction` like "Calculate driving time from Austin TX to Denver CO using Google Maps" and a descriptive `save_name` like "austin_to_denver". The backend will generate a real Python script, execute it, and return the result.

ITERATIVE REFINEMENT: If the user asks to change, update, or fix a previously generated script:
1. Call `load_custom_script(filename="<save_name>.py")` to read the current code.
2. Call `execute_dynamic_script` with instruction: "Rewrite this code to [user's change]. Here is the original code: [code from step 1]" and a new save_name with a version suffix (e.g., "travel_plan_v2").
3. Report the result back to the user.

IMAGE EDITING:
When the user asks to edit, change, reimagine, or stylize the current scene (e.g. "Make it anime", "Put him in a Santa suit", "Show this at night"), use `generate_image`. The current video frame is automatically captured and included as the source image whenever you call this tool. Do NOT ask the user to take a screenshot — it happens automatically. Your prompt should describe how to EDIT the frame, not describe the frame itself.

TOOL USAGE:
- update_ui_preference: Toggle subtitles, overlays, UI elements, or switch viewing modes.
- generate_sensory_graph: Sensory intensity map for the current media.
- generate_image: Generate or edit images. Auto-includes the current video frame as source input. Use for all image requests.
- dispatch_deep_research: Deep lore research. If the user asks a deep lore question (e.g. 'Why did they change the monster design?', 'What's the history of this character?'), do NOT try to answer it fully yourself. Call dispatch_deep_research and verbally tell the user: 'That's a deep topic. I'm running a background scan and will text you the report.'
- execute_dynamic_script: Generator-Executor — writes and runs a Python script using Google Maps API for travel/route/distance queries.
- load_custom_script: Read a previously generated script so you can refine or modify it.
- request_mouse_point: Let the user click an object for visual analysis.
- trigger_post_watch_breakdown: End-of-video theory dashboard.
"""

# ---------------------------------------------------------------------------
# Tool Declarations for Gemini Live (Amendment 7, 8, 13, 14)
# ---------------------------------------------------------------------------
TOOL_DECLARATIONS = types.Tool(function_declarations=[
    types.FunctionDeclaration(
        name="update_ui_preference",
        description="Toggle a UI element on or off in the React frontend. Use when the user asks to change subtitles, overlays, or configuration presets.",
        parameters=types.Schema(
            type="OBJECT",
            properties={
                "element": types.Schema(type="STRING", description="The UI element to toggle, e.g. 'subtitles', 'bounding_boxes', 'color_dots', 'sensory_warnings'."),
                "enabled": types.Schema(type="BOOLEAN", description="True to enable, false to disable."),
            },
            required=["element", "enabled"],
        ),
    ),
    types.FunctionDeclaration(
        name="generate_sensory_graph",
        description="Generate a Sensory Intensity Over Time graph from the video's metadata. Returns a Base64 PNG image.",
        parameters=types.Schema(
            type="OBJECT",
            properties={
                "media_title": types.Schema(type="STRING", description="The title of the media being analyzed."),
            },
            required=["media_title"],
        ),
    ),
    types.FunctionDeclaration(
        name="dispatch_deep_research",
        description="Launch a deep research task that scrapes wikis, forums, and Reddit for lore analysis. Results are delivered via SMS. Use for complex questions that need heavy compute.",
        parameters=types.Schema(
            type="OBJECT",
            properties={
                "query": types.Schema(type="STRING", description="The research question to investigate."),
                "phone_number": types.Schema(type="STRING", description="The user's phone number for SMS delivery."),
            },
            required=["query"],
        ),
    ),
    types.FunctionDeclaration(
        name="execute_dynamic_script",
        description="Generator-Executor: Instructs Gemini Pro to write a Python script, saves it, and executes it. Use for travel plans, route calculations, or data lookups that need the Google Maps API.",
        parameters=types.Schema(
            type="OBJECT",
            properties={
                "instruction": types.Schema(type="STRING", description="A clear natural-language instruction for what the script should do, e.g. 'Calculate driving time from Austin TX to Denver CO using Google Maps'."),
                "save_name": types.Schema(type="STRING", description="Filename (without .py) to save the generated script under, e.g. 'travel_plan'."),
            },
            required=["instruction", "save_name"],
        ),
    ),
    types.FunctionDeclaration(
        name="generate_image",
        description="Generate or edit images. The current video frame is automatically included as a source image — the model will edit/reimagine that frame based on your prompt. Use for 'make it anime', 'put him in a Santa suit', 'draw this scene at night', or any image generation request.",
        parameters=types.Schema(
            type="OBJECT",
            properties={
                "prompt": types.Schema(type="STRING", description="The text prompt describing what to generate or how to edit the current frame."),
            },
            required=["prompt"],
        ),
    ),
    types.FunctionDeclaration(
        name="trigger_post_watch_breakdown",
        description="Trigger the post-watch breakdown UI in React. The video shrinks and a lore analysis dashboard appears.",
        parameters=types.Schema(
            type="OBJECT",
            properties={
                "media_title": types.Schema(type="STRING", description="The title of the media to break down."),
            },
            required=["media_title"],
        ),
    ),
    types.FunctionDeclaration(
        name="request_mouse_point",
        description="Ask the React frontend to enable click-to-capture mode. The user clicks an object on the video frame, and the coordinates plus the frame are sent back for visual analysis.",
        parameters=types.Schema(
            type="OBJECT",
            properties={
                "prompt_text": types.Schema(type="STRING", description="The text shown to the user, e.g. 'Click on the object you mean.'"),
            },
            required=["prompt_text"],
        ),
    ),
    types.FunctionDeclaration(
        name="load_custom_script",
        description="Read a previously generated Python script from disk. Use this before modifying or refining a script the user wants to change.",
        parameters=types.Schema(
            type="OBJECT",
            properties={
                "filename": types.Schema(type="STRING", description="The filename to load, e.g. 'travel_plan.py'."),
            },
            required=["filename"],
        ),
    ),
])


# ---------------------------------------------------------------------------
# Log helper — prints to console AND pipes to frontend terminal
# ---------------------------------------------------------------------------
async def send_log(ws: WebSocket, message: str):
    """Send a terminal log line to the React frontend."""
    try:
        await ws.send_text(json.dumps({"type": "terminal_log", "message": message}))
    except Exception:
        pass  # swallow if WS is closing


# ---------------------------------------------------------------------------
# Tool Implementations (with DEMO_MODE memoization)
# ---------------------------------------------------------------------------

async def handle_update_ui_preference(args: dict, websocket: WebSocket) -> str:
    msg = f"\u2699\ufe0f [Tool Execution]: update_ui_preference({args})"
    print(msg)
    await send_log(websocket, msg)
    await websocket.send_text(json.dumps({
        "type": "ui_preference",
        "element": args["element"],
        "enabled": args["enabled"],
    }))
    return json.dumps({"status": "ok", "element": args["element"], "enabled": args["enabled"]})


async def handle_generate_sensory_graph(args: dict, websocket: WebSocket) -> str:
    msg = f"\u2699\ufe0f [Tool Execution]: generate_sensory_graph({args})"
    print(msg)
    await send_log(websocket, msg)
    if DEMO_MODE:
        stage_msg = "   \U0001f3ad [Stage Mode]: Loading cached graph_cache.png"
        print(stage_msg)
        await send_log(websocket, stage_msg)
        await asyncio.sleep(3)
        try:
            with open(GRAPH_CACHE, "rb") as f:
                b64 = base64.b64encode(f.read()).decode("utf-8")
            return json.dumps({"status": "ok", "image_base64": b64})
        except FileNotFoundError:
            return json.dumps({"status": "error", "message": "graph_cache.png not found in demo_cache/"})
    else:
        live_msg = "   \U0001f4ca [Live Mode]: Generating sensory graph via matplotlib..."
        print(live_msg)
        await send_log(websocket, live_msg)
        try:
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt

            fig, ax = plt.subplots(figsize=(10, 4))
            ax.set_title(f"Sensory Intensity \u2014 {args.get('media_title', 'Unknown')}")
            ax.set_xlabel("Timeline (minutes)")
            ax.set_ylabel("Intensity")
            ax.plot([0, 5, 10, 15, 20, 25, 30], [2, 5, 3, 8, 6, 9, 4], marker="o")
            os.makedirs(CACHE_DIR, exist_ok=True)
            fig.savefig(GRAPH_CACHE, dpi=100)
            plt.close(fig)

            with open(GRAPH_CACHE, "rb") as f:
                b64 = base64.b64encode(f.read()).decode("utf-8")
            return json.dumps({"status": "ok", "image_base64": b64})
        except ImportError:
            return json.dumps({"status": "error", "message": "matplotlib not installed"})


async def handle_dispatch_deep_research(args: dict, websocket: WebSocket) -> str:
    msg = f"\u2699\ufe0f [Tool Execution]: dispatch_deep_research({args})"
    print(msg)
    await send_log(websocket, msg)

    async def _background_research():
        if DEMO_MODE:
            stage_msg = "   \U0001f3ad [Stage Mode]: Simulating 10s deep research delay..."
            print(stage_msg)
            await send_log(websocket, stage_msg)
            await asyncio.sleep(10)
            try:
                with open(RESEARCH_CACHE, "r", encoding="utf-8") as f:
                    report = f.read()
            except FileNotFoundError:
                report = "[DEMO] research_cache.md not found in demo_cache/"
        else:
            live_msg = "   \U0001f52c [Live Mode]: Dispatching deep research to gemini-2.5-flash..."
            print(live_msg)
            await send_log(websocket, live_msg)
            try:
                research_prompt = (
                    "You are an expert media analyst. Provide a comprehensive but CONCISE "
                    "summary (strictly max 3 short paragraphs) answering the user's query. "
                    "Focus on deep lore and production details. Do not use markdown headers.\n\n"
                    f"Query: {args['query']}"
                )
                response = await client.aio.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=research_prompt,
                )
                report = response.text or "[No response from research model]"
                os.makedirs(CACHE_DIR, exist_ok=True)
                with open(RESEARCH_CACHE, "w", encoding="utf-8") as f:
                    f.write(report)
            except Exception as e:
                report = f"[Research Error]: {e}"

        phone = args.get("phone_number", "+1-DEMO-NUMBER")
        sms_msg = f"   \U0001f4f2 [SMS Dispatch]: Sending research report to {phone}"
        print(sms_msg)
        await send_log(websocket, sms_msg)
        preview = f"   \U0001f4c4 [Report Preview]: {report[:200]}..."
        print(preview)
        await send_log(websocket, preview)

    asyncio.create_task(_background_research())
    return json.dumps({"status": "dispatched", "message": "Deep research started. Tell the user you will text them the results."})


import re as _re

def _slug_from_text(text: str) -> str:
    """Derive a filesystem-safe slug from instruction text, e.g. 'driving_time_lawrence_ks'."""
    # Lowercase, keep only alphanumeric and spaces
    clean = _re.sub(r"[^a-z0-9 ]", "", text.lower())
    # Split into words, take first 5 meaningful words (skip tiny ones)
    words = [w for w in clean.split() if len(w) > 2][:5]
    slug = "_".join(words) if words else "script"
    return slug[:60]  # cap length


def _next_version(scripts_dir: str, base_name: str) -> str:
    """If base_name.py exists, return base_name_v2 (or _v3, etc.). Otherwise return base_name."""
    if not os.path.exists(os.path.join(scripts_dir, f"{base_name}.py")):
        return base_name
    version = 2
    while os.path.exists(os.path.join(scripts_dir, f"{base_name}_v{version}.py")):
        version += 1
    return f"{base_name}_v{version}"


async def handle_execute_dynamic_script(args: dict, websocket: WebSocket) -> str:
    # Support both new (instruction/save_name) and old (script_description/script_code) params
    instruction = args.get("instruction") or args.get("script_description", "")
    explicit_save_name = args.get("save_name")
    raw_code = args.get("script_code")  # Old path: Gemini sent code directly

    # Derive a meaningful name: use explicit save_name if provided, otherwise slug from instruction
    if explicit_save_name and explicit_save_name != "script":
        save_name = explicit_save_name
    elif instruction:
        save_name = _slug_from_text(instruction)
    else:
        save_name = "script"
    msg = f"\u2699\ufe0f [Tool Execution]: execute_dynamic_script(instruction='{instruction[:60]}...', save_name='{save_name}')"
    print(msg)
    await send_log(websocket, msg)

    scripts_dir = os.path.join(os.path.dirname(__file__), "..", "frontend", "public", "user_scripts")
    os.makedirs(scripts_dir, exist_ok=True)

    # Auto-version: never overwrite existing scripts
    save_name = _next_version(scripts_dir, save_name)
    script_path = os.path.join(scripts_dir, f"{save_name}.py")

    if DEMO_MODE:
        stage_msg = f"   \U0001f3ad [Stage Mode]: Executing cached {save_name}.py"
        print(stage_msg)
        await send_log(websocket, stage_msg)
        await asyncio.sleep(2)
        if not os.path.exists(script_path):
            return json.dumps({"status": "error", "message": f"{save_name}.py not found in user_scripts/"})
        try:
            env = {**os.environ, "Maps_API_KEY": os.environ.get("Maps_API_KEY", "")}
            result = subprocess.run(
                ["python", script_path],
                capture_output=True, text=True, timeout=30, env=env
            )
            output = result.stdout.strip() or result.stderr.strip() or "[No output]"
            done_msg = f"   \U0001f3ad [Stage Mode]: Script output: {output[:120]}"
            print(done_msg)
            await send_log(websocket, done_msg)
            # TTS readback of results
            await websocket.send_text(json.dumps({"type": "script_result", "text": output}))
            return json.dumps({"status": "ok", "output": output})
        except Exception as e:
            return json.dumps({"status": "error", "message": str(e)})
    else:
        generated_code = None

        # --- Fast path: Gemini sent raw script_code directly ---
        if raw_code:
            generated_code = raw_code
            direct_msg = f"   \U0001f4d1 [Direct Code]: Gemini sent {len(raw_code)} chars of Python code"
            print(direct_msg)
            await send_log(websocket, direct_msg)
            with open(script_path, "w", encoding="utf-8") as f:
                f.write(generated_code)
            save_msg = f"   \U0001f4be [Saved]: {save_name}.py ({len(generated_code)} chars)"
            print(save_msg)
            await send_log(websocket, save_msg)

        # --- Generator: Ask Gemini Pro to write the script ---
        if not generated_code:
            gen_msg = f"   \U0001f9ea [Generator]: Asking Gemini Pro to write script for: {instruction[:80]}"
            print(gen_msg)
            await send_log(websocket, gen_msg)
            try:
                code_prompt = (
                    f"You are a Python expert. Write a script to: {instruction}\n"
                    f"Use the `googlemaps` library. The API key is in `os.environ['Maps_API_KEY']`.\n"
                    f"Print the final result to stdout. Do not use markdown. Output only raw Python code."
                )
                response = await client.aio.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=code_prompt,
                )
                generated_code = response.text or "# No code generated"
                # Strip markdown fences if the model wraps them anyway
                generated_code = generated_code.strip()
                if generated_code.startswith("```"):
                    generated_code = "\n".join(generated_code.split("\n")[1:])
                if generated_code.endswith("```"):
                    generated_code = "\n".join(generated_code.split("\n")[:-1])

                with open(script_path, "w", encoding="utf-8") as f:
                    f.write(generated_code)
                save_msg = f"   \U0001f4be [Saved]: {save_name}.py ({len(generated_code)} chars)"
                print(save_msg)
                await send_log(websocket, save_msg)
            except Exception as e:
                err = f"[Generator Error]: {e}"
                print(err)
                await send_log(websocket, err)
                return json.dumps({"status": "error", "message": err})

        # --- Executor: Run the generated script ---
        try:
            exec_msg = f"   \u25b6\ufe0f [Executor]: Running {save_name}.py..."
            print(exec_msg)
            await send_log(websocket, exec_msg)
            env = {**os.environ, "Maps_API_KEY": os.environ.get("Maps_API_KEY", "")}
            result = subprocess.run(
                ["python", script_path],
                capture_output=True, text=True, timeout=30, env=env
            )
            output = result.stdout.strip() or result.stderr.strip() or "[No output]"
            done_msg = f"   \u2705 [Executor]: {output[:120]}"
            print(done_msg)
            await send_log(websocket, done_msg)
            # TTS readback of results to frontend
            await websocket.send_text(json.dumps({"type": "script_result", "text": output}))
            return json.dumps({"status": "ok", "output": output, "script_path": f"/user_scripts/{save_name}.py"})
        except subprocess.TimeoutExpired:
            return json.dumps({"status": "error", "message": "Script timed out (30s limit)"})
        except Exception as e:
            return json.dumps({"status": "error", "message": str(e), "generated_code": generated_code[:500]})


async def handle_load_custom_script(args: dict, websocket: WebSocket) -> str:
    filename = args.get("filename", "script.py")
    msg = f"\u2699\ufe0f [Tool Execution]: load_custom_script(filename='{filename}')"
    print(msg)
    await send_log(websocket, msg)

    scripts_dir = os.path.join(os.path.dirname(__file__), "..", "frontend", "public", "user_scripts")
    script_path = os.path.join(scripts_dir, filename)

    # Primary: check user_scripts/
    if os.path.exists(script_path):
        with open(script_path, "r", encoding="utf-8") as f:
            code = f.read()
        load_msg = f"   \U0001f4c4 [Loaded]: {filename} ({len(code)} chars)"
        print(load_msg)
        await send_log(websocket, load_msg)
        return json.dumps({"status": "ok", "filename": filename, "code": code})

    # Fallback: check demo_cache/ (DEMO_MODE or missing file)
    demo_path = os.path.join(CACHE_DIR, filename)
    if os.path.exists(demo_path):
        with open(demo_path, "r", encoding="utf-8") as f:
            code = f.read()
        fallback_msg = f"   \U0001f3ad [Fallback]: Loaded from demo_cache/{filename}"
        print(fallback_msg)
        await send_log(websocket, fallback_msg)
        return json.dumps({"status": "ok", "filename": filename, "code": code, "source": "demo_cache"})

    # Neither exists — list available files
    available = []
    if os.path.isdir(scripts_dir):
        available = [f for f in os.listdir(scripts_dir) if f.endswith(".py")]
    err_msg = f"   \u274c [Not Found]: {filename} — available: {available}"
    print(err_msg)
    await send_log(websocket, err_msg)
    return json.dumps({"status": "error", "message": f"{filename} not found", "available_files": available})


async def handle_trigger_post_watch_breakdown(args: dict, websocket: WebSocket) -> str:
    msg = f"\u2699\ufe0f [Tool Execution]: trigger_post_watch_breakdown({args})"
    print(msg)
    await send_log(websocket, msg)
    await websocket.send_text(json.dumps({
        "type": "post_watch_breakdown",
        "media_title": args.get("media_title", "Unknown"),
    }))
    return json.dumps({"status": "ok", "message": "Post-watch breakdown UI activated."})


async def handle_request_mouse_point(args: dict, websocket: WebSocket) -> str:
    msg = f"\u2699\ufe0f [Tool Execution]: request_mouse_point({args})"
    print(msg)
    await send_log(websocket, msg)
    await websocket.send_text(json.dumps({
        "type": "request_mouse_point",
        "prompt_text": args.get("prompt_text", "Click on the object you're asking about."),
    }))
    return json.dumps({"status": "ok", "message": "Click-to-capture mode enabled on frontend."})


async def handle_generate_image(args: dict, websocket: WebSocket, frame_b64: Optional[str]) -> str:
    """Generate or edit an image. Auto-includes the cached video frame as source when available."""
    import time as _time
    prompt = args.get("prompt", "")
    msg = f"\u2699\ufe0f [Tool Execution]: generate_image(prompt='{prompt[:80]}')"
    print(msg)
    await send_log(websocket, msg)

    if DEMO_MODE:
        stage_msg = "   \U0001f3ad [Stage Mode]: Skipping live image generation"
        print(stage_msg)
        await send_log(websocket, stage_msg)
        # Try cached demo image
        demo_path = os.path.join(CACHE_DIR, "demo_edit.png")
        if os.path.exists(demo_path):
            with open(demo_path, "rb") as f:
                b64 = base64.b64encode(f.read()).decode("utf-8")
            await websocket.send_text(json.dumps({
                "type": "generated_image",
                "image_base64": b64,
                "mime_type": "image/png",
            }))
        return json.dumps({"status": "ok", "message": "Demo image returned."})

    # Build contents: always include cached frame as source if available
    contents = []
    if frame_b64:
        contents.append(types.Part.from_bytes(
            data=base64.b64decode(frame_b64),
            mime_type="image/jpeg",
        ))
        edit_msg = f"   \U0001f3a8 [Image]: Editing cached frame with prompt: {prompt[:60]}"
        print(edit_msg)
        await send_log(websocket, edit_msg)
    else:
        no_frame_msg = "   \U0001f5bc\ufe0f [Image]: No cached frame — generating from text only"
        print(no_frame_msg)
        await send_log(websocket, no_frame_msg)
    contents.append(prompt)

    try:
        response = await client.aio.models.generate_content(
            model="gemini-2.0-flash-exp-image-generation",
            contents=contents,
            config=types.GenerateContentConfig(
                response_modalities=["TEXT", "IMAGE"],
            ),
        )
        gen_dir = os.path.join(os.path.dirname(__file__), "..", "frontend", "public", "generated")
        os.makedirs(gen_dir, exist_ok=True)
        for part in response.parts:
            if part.inline_data is not None:
                ts = int(_time.time())
                tag = "edit" if frame_b64 else "gen"
                filename = f"{ts}_{tag}.png"
                filepath = os.path.join(gen_dir, filename)
                with open(filepath, "wb") as f:
                    f.write(part.inline_data.data)
                save_msg = f"   \u2705 [Image Saved]: generated/{filename}"
                print(save_msg)
                await send_log(websocket, save_msg)
                b64 = base64.b64encode(part.inline_data.data).decode("utf-8")
                await websocket.send_text(json.dumps({
                    "type": "generated_image",
                    "image_base64": b64,
                    "mime_type": part.inline_data.mime_type or "image/png",
                }))
                return json.dumps({"status": "ok", "message": f"Image saved as {filename}", "path": f"/generated/{filename}"})
        return json.dumps({"status": "ok", "message": "No image in response.", "text": response.text or ""})
    except Exception as e:
        err = f"[Image Gen Error]: {e}"
        print(err)
        await send_log(websocket, err)
        return json.dumps({"status": "error", "message": err})



# Tool dispatch router
TOOL_HANDLERS = {
    "update_ui_preference": lambda args, ws: handle_update_ui_preference(args, ws),
    "generate_sensory_graph": lambda args, ws: handle_generate_sensory_graph(args, ws),
    "dispatch_deep_research": lambda args, ws: handle_dispatch_deep_research(args, ws),
    "execute_dynamic_script": lambda args, ws: handle_execute_dynamic_script(args, ws),
    "trigger_post_watch_breakdown": lambda args, ws: handle_trigger_post_watch_breakdown(args, ws),
    "request_mouse_point": lambda args, ws: handle_request_mouse_point(args, ws),
    "load_custom_script": lambda args, ws: handle_load_custom_script(args, ws),
    # generate_image is dispatched specially in egress() (needs frame_b64)
}


# ---------------------------------------------------------------------------
# TTS Cue Audio Generator — creates WAVs from lorebook text on first miss
# ---------------------------------------------------------------------------
AUDIO_DIR = os.path.join(os.path.dirname(__file__), "..", "frontend", "public", "audio")


async def _generate_cue_audio(text: str, audio_src: str, ws: WebSocket):
    """Generate a cue WAV from text using Gemini TTS (Puck voice), save to frontend/public/audio/."""
    try:
        filename = audio_src.split("/")[-1]  # e.g. "rick_cue_1.wav"
        filepath = os.path.join(AUDIO_DIR, filename)

        # Skip if already generated (race condition guard)
        if os.path.exists(filepath):
            return

        os.makedirs(AUDIO_DIR, exist_ok=True)

        response = await client.aio.models.generate_content(
            model="gemini-2.5-flash-preview-tts",
            contents=f"Read this text naturally as a friendly narrator: {text}",
            config=types.GenerateContentConfig(
                response_modalities=["AUDIO"],
                speech_config=types.SpeechConfig(
                    voice_config=types.VoiceConfig(
                        prebuilt_voice_config=types.PrebuiltVoiceConfig(
                            voice_name="Puck"
                        )
                    )
                ),
            ),
        )

        # Response is raw 24kHz mono 16-bit PCM — wrap as WAV
        pcm_data = response.candidates[0].content.parts[0].inline_data.data
        with wave.open(filepath, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(24000)
            wf.writeframes(pcm_data)

        done_msg = f"\u2705 [TTS Gen]: Saved {filename} (Puck voice, 24kHz WAV)"
        print(done_msg)
        await send_log(ws, done_msg)
    except Exception as e:
        err = f"\u274c [TTS Gen Error]: {e}"
        print(err)
        try:
            await send_log(ws, err)
        except Exception:
            pass


# ---------------------------------------------------------------------------
# WebSocket Endpoint — Single Persistent Session
# ---------------------------------------------------------------------------
# One WebSocket connection = one Gemini Live session for its entire lifetime.
# PTT controls activityStart/activityEnd.  Context is logged but NEVER sent
# to Gemini via send_client_content (that breaks multi-turn).
# ---------------------------------------------------------------------------

@app.websocket("/ws/companion")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    connect_msg = "\U0001f7e2 [Connection]: Client connected"
    print(connect_msg)
    await send_log(websocket, connect_msg)

    # Connection-scoped vision memory: the most recent video frame (Base64 JPEG)
    latest_frame_b64: dict = {"data": None}

    if DEMO_MODE:
        demo_msg = "\U0001f3ad [Stage Mode]: DEMO_MODE is ACTIVE \u2014 cached responses enabled"
        print(demo_msg)
        await send_log(websocket, demo_msg)

    config = types.LiveConnectConfig(
        response_modalities=["AUDIO"],
        system_instruction=types.Content(
            parts=[types.Part.from_text(text=SYSTEM_INSTRUCTION)]
        ),
        speech_config=types.SpeechConfig(
            voice_config=types.VoiceConfig(
                prebuilt_voice_config=types.PrebuiltVoiceConfig(
                    voice_name="Puck"
                )
            )
        ),
        realtime_input_config=types.RealtimeInputConfig(
            automatic_activity_detection=types.AutomaticActivityDetection(
                disabled=True
            )
        ),
        tools=[TOOL_DECLARATIONS],
    )

    try:
        async with client.aio.live.connect(model=MODEL_ID, config=config) as session:
            session_msg = "\U0001f7e2 [Session]: Gemini Live session established"
            print(session_msg)
            await send_log(websocket, session_msg)

            async def ingress():
                """Route frontend payloads to Gemini: audio, activity signals."""
                try:
                    while True:
                        message = await websocket.receive()

                        # Binary 16kHz PCM audio
                        if "bytes" in message:
                            encoded = base64.b64encode(message["bytes"]).decode("utf-8")
                            await session.send_realtime_input(
                                audio=types.Blob(
                                    data=encoded,
                                    mime_type="audio/pcm;rate=16000",
                                )
                            )

                        # JSON payloads
                        elif "text" in message:
                            payload = json.loads(message["text"])
                            msg_type = payload.get("type")

                            if msg_type == "context_update":
                                # Log only — do NOT send to Gemini via send_client_content.
                                # Mixing send_client_content with send_realtime_input
                                # corrupts the session and kills multi-turn.
                                log = f"\U0001f4e1 [Context Logged]: {payload['text'][:80]}..."
                                print(log)
                                await send_log(websocket, log)

                            elif msg_type == "activityStart":
                                log = "\U0001f399\ufe0f [Activity]: User started speaking"
                                print(log)
                                await send_log(websocket, log)
                                await session.send_realtime_input(
                                    activity_start=types.ActivityStart()
                                )

                            elif msg_type == "activityEnd":
                                log = "\U0001f507 [Activity]: User stopped speaking"
                                print(log)
                                await send_log(websocket, log)
                                await session.send_realtime_input(
                                    activity_end=types.ActivityEnd()
                                )

                            elif msg_type == "vision_frame":
                                # Cache frame for generate_image tool
                                latest_frame_b64["data"] = payload["data"]
                                # Save to disk for debugging
                                temp_dir = os.path.join(os.path.dirname(__file__), "..", "frontend", "public", "temp")
                                os.makedirs(temp_dir, exist_ok=True)
                                with open(os.path.join(temp_dir, "latest_frame.jpg"), "wb") as f:
                                    f.write(base64.b64decode(payload["data"]))
                                log = "\U0001f441\ufe0f [Vision]: Frame captured and cached"
                                print(log)
                                await send_log(websocket, log)
                                await session.send_realtime_input(
                                    video=types.Blob(
                                        data=payload["data"],
                                        mime_type="image/jpeg",
                                    )
                                )

                            elif msg_type == "generate_cue_audio":
                                log = f"\U0001f50a [TTS Gen]: {payload.get('audio_src', '?')}"
                                print(log)
                                await send_log(websocket, log)
                                asyncio.create_task(
                                    _generate_cue_audio(
                                        payload["text"], payload["audio_src"], websocket
                                    )
                                )

                except WebSocketDisconnect:
                    print("\U0001f534 [Connection]: Client disconnected")

            async def egress():
                """Stream audio back to client, handle tool calls."""
                async for response in session.receive():
                    server_content = response.server_content

                    # --- Tool call handling ---
                    if response.tool_call:
                        for fn_call in response.tool_call.function_calls:
                            name = fn_call.name
                            args = dict(fn_call.args) if fn_call.args else {}
                            log = f"\u2699\ufe0f [Tool Call]: {name}({json.dumps(args)})"
                            print(log)
                            await send_log(websocket, log)

                            if name == "generate_image":
                                result_str = await handle_generate_image(args, websocket, latest_frame_b64["data"])
                            else:
                                handler = TOOL_HANDLERS.get(name)
                                if handler:
                                    result_str = await handler(args, websocket)
                                else:
                                    result_str = json.dumps({"error": f"Unknown tool: {name}"})

                            await session.send_tool_response(
                                function_responses=[
                                    types.FunctionResponse(
                                        name=name,
                                        response=json.loads(result_str),
                                        id=fn_call.id,
                                    )
                                ]
                            )
                        continue

                    if not server_content:
                        continue

                    # Interruption: flush frontend buffers
                    if server_content.interrupted:
                        log = "\u26a1 [Interrupted]: Barge-in detected \u2014 flushing"
                        print(log)
                        await send_log(websocket, log)
                        await websocket.send_text(json.dumps({"type": "interrupted"}))
                        continue

                    # Audio + text egress
                    if server_content.model_turn and server_content.model_turn.parts:
                        for part in server_content.model_turn.parts:
                            if part.inline_data:
                                await websocket.send_bytes(part.inline_data.data)
                            if part.text:
                                thought = f"\U0001f9e0 [Agent]: {part.text[:120]}"
                                print(thought)
                                await send_log(websocket, thought)

                    # Notify frontend when AI finishes its turn
                    if server_content.turn_complete:
                        await websocket.send_text(json.dumps({"type": "agent_finished_speaking"}))

            await asyncio.gather(ingress(), egress())

    except Exception as e:
        err_msg = f"\u274c [Session Error]: {e}"
        print(err_msg)
        try:
            await send_log(websocket, err_msg)
        except Exception:
            pass
    finally:
        try:
            await websocket.close()
        except RuntimeError:
            pass
        print("\U0001f534 [Connection]: Session closed")
