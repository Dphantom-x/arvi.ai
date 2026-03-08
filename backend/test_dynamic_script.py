"""
Test the execute_dynamic_script tool handler directly.

Tests both paths:
1. Old path: Gemini sends raw script_code + script_description
2. New path: Gemini sends instruction + save_name (Generator-Executor)

Run: python test_dynamic_script.py
"""
import asyncio
import json
import os
import sys

# Fix Windows console encoding for emoji
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# Add backend to path
sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))
os.environ.pop("GOOGLE_GENAI_USE_VERTEXAI", None)


class MockWebSocket:
    """Fake WebSocket that captures messages for inspection."""
    def __init__(self):
        self.sent_texts = []
        self.sent_bytes = []

    async def send_text(self, data: str):
        parsed = json.loads(data)
        self.sent_texts.append(parsed)
        if parsed.get("type") == "terminal_log":
            print(f"  [LOG] {parsed['message']}")

    async def send_bytes(self, data: bytes):
        self.sent_bytes.append(data)


async def test_old_path_raw_code():
    """Test: Gemini sends script_code directly (old param names)."""
    print("\n" + "=" * 60)
    print("TEST 1: Old path — raw script_code from Gemini")
    print("=" * 60)

    from server import handle_execute_dynamic_script

    ws = MockWebSocket()
    args = {
        "script_code": (
            "distance_miles = 1850\n"
            "average_speed_mph = 65\n"
            "driving_time_hours = distance_miles / average_speed_mph\n"
            "print(f'Distance: {distance_miles} miles')\n"
            "print(f'Driving time: {driving_time_hours:.1f} hours')\n"
        ),
        "script_description": "Calculate driving time from Lawrence KS to Palo Alto CA",
    }

    result_json = await handle_execute_dynamic_script(args, ws)
    result = json.loads(result_json)

    print(f"\n  Result status: {result.get('status')}")
    print(f"  Output: {result.get('output')}")
    print(f"  Script path: {result.get('script_path')}")

    # Verify file was saved
    scripts_dir = os.path.join(os.path.dirname(__file__), "..", "frontend", "public", "user_scripts")
    saved_path = os.path.join(scripts_dir, "script.py")
    file_exists = os.path.exists(saved_path)
    print(f"  File saved: {file_exists}")
    if file_exists:
        with open(saved_path) as f:
            print(f"  File contents:\n    {f.read().replace(chr(10), chr(10) + '    ')}")

    assert result["status"] == "ok", f"Expected 'ok', got '{result['status']}'"
    assert "1850" in result["output"], f"Expected '1850' in output, got: {result['output']}"
    assert file_exists, "Script file was not saved"
    print("  ✅ PASSED")


async def test_new_path_generator():
    """Test: Gemini sends instruction + save_name (Generator-Executor)."""
    print("\n" + "=" * 60)
    print("TEST 2: New path — Generator-Executor (instruction + save_name)")
    print("=" * 60)

    from server import handle_execute_dynamic_script

    ws = MockWebSocket()
    args = {
        "instruction": "Print 'Hello from Generator-Executor!' and calculate 42 * 37",
        "save_name": "test_gen_exec",
    }

    result_json = await handle_execute_dynamic_script(args, ws)
    result = json.loads(result_json)

    print(f"\n  Result status: {result.get('status')}")
    print(f"  Output: {result.get('output')}")
    print(f"  Script path: {result.get('script_path')}")

    # Verify file was saved
    scripts_dir = os.path.join(os.path.dirname(__file__), "..", "frontend", "public", "user_scripts")
    saved_path = os.path.join(scripts_dir, "test_gen_exec.py")
    file_exists = os.path.exists(saved_path)
    print(f"  File saved: {file_exists}")
    if file_exists:
        with open(saved_path) as f:
            print(f"  File contents:\n    {f.read().replace(chr(10), chr(10) + '    ')}")

    assert result["status"] == "ok", f"Expected 'ok', got '{result['status']}': {result.get('message', '')}"
    assert file_exists, "Script file was not saved"
    print("  ✅ PASSED")


async def test_demo_mode():
    """Test: DEMO_MODE executes a pre-cached script."""
    print("\n" + "=" * 60)
    print("TEST 3: DEMO_MODE — execute pre-cached script")
    print("=" * 60)

    # Pre-create a script in user_scripts/
    scripts_dir = os.path.join(os.path.dirname(__file__), "..", "frontend", "public", "user_scripts")
    os.makedirs(scripts_dir, exist_ok=True)
    cached_path = os.path.join(scripts_dir, "demo_test.py")
    with open(cached_path, "w") as f:
        f.write("print('Cached script executed successfully!')\nprint(f'2 + 2 = {2 + 2}')\n")

    # Temporarily enable DEMO_MODE
    import server
    original = server.DEMO_MODE
    server.DEMO_MODE = True

    ws = MockWebSocket()
    args = {"instruction": "doesn't matter in demo", "save_name": "demo_test"}

    result_json = await server.handle_execute_dynamic_script(args, ws)
    result = json.loads(result_json)

    server.DEMO_MODE = original  # Restore

    print(f"\n  Result status: {result.get('status')}")
    print(f"  Output: {result.get('output')}")

    assert result["status"] == "ok", f"Expected 'ok', got '{result['status']}'"
    assert "Cached script executed successfully" in result["output"]
    print("  ✅ PASSED")


async def main():
    print("🧪 Dynamic Script Tool — Integration Tests")
    print(f"   DEMO_MODE: {os.environ.get('DEMO_MODE', 'false')}")

    passed = 0
    failed = 0

    # Test 1: Old path (always works, no API call needed)
    try:
        await test_old_path_raw_code()
        passed += 1
    except Exception as e:
        print(f"  ❌ FAILED: {e}")
        failed += 1

    # Test 2: New path (needs Gemini API — skip if no key)
    api_key = os.environ.get("GOOGLE_API_KEY")
    if api_key:
        try:
            await test_new_path_generator()
            passed += 1
        except Exception as e:
            print(f"  ❌ FAILED: {e}")
            failed += 1
    else:
        print("\n  ⏭️ TEST 2 SKIPPED — no GOOGLE_API_KEY set")

    # Test 3: DEMO_MODE
    try:
        await test_demo_mode()
        passed += 1
    except Exception as e:
        print(f"  ❌ FAILED: {e}")
        failed += 1

    print(f"\n{'=' * 60}")
    print(f"Results: {passed} passed, {failed} failed")
    print("=" * 60)
    return failed == 0


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
