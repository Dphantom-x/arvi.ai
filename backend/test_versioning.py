"""
Test auto-naming and auto-versioning of execute_dynamic_script.
Run: python test_versioning.py
"""
import asyncio
import json
import os
import sys
import shutil

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))
os.environ.pop("GOOGLE_GENAI_USE_VERTEXAI", None)

from server import _slug_from_text, _next_version, handle_execute_dynamic_script


class MockWebSocket:
    def __init__(self):
        self.sent = []
    async def send_text(self, data: str):
        parsed = json.loads(data)
        self.sent.append(parsed)
        if parsed.get("type") == "terminal_log":
            print(f"  [LOG] {parsed['message']}")


# Use a temp dir so we don't pollute user_scripts
TEST_DIR = os.path.join(os.path.dirname(__file__), "_test_scripts_tmp")


def test_slug_from_text():
    print("\n=== TEST: _slug_from_text ===")
    cases = [
        ("Calculate driving time from Lawrence KS to Palo Alto CA", "calculate_driving_time_from_lawrence"),
        ("Print hello world", "print_hello_world"),
        ("", "script"),
        ("a b c", "script"),  # all words <= 2 chars
        ("Route from NYC to LA with stops", "route_from_nyc_with_stops"),
    ]
    for text, expected in cases:
        result = _slug_from_text(text)
        status = "PASS" if result == expected else "FAIL"
        print(f"  [{status}] '{text[:50]}' -> '{result}' (expected '{expected}')")
        assert result == expected, f"Got '{result}'"
    print("  All slug tests passed!")


def test_next_version():
    print("\n=== TEST: _next_version ===")
    # Clean slate
    if os.path.exists(TEST_DIR):
        shutil.rmtree(TEST_DIR)
    os.makedirs(TEST_DIR)

    # No file exists -> return base name
    result = _next_version(TEST_DIR, "travel_plan")
    assert result == "travel_plan", f"Expected 'travel_plan', got '{result}'"
    print("  [PASS] No existing file -> 'travel_plan'")

    # Create travel_plan.py, should bump to _v2
    open(os.path.join(TEST_DIR, "travel_plan.py"), "w").close()
    result = _next_version(TEST_DIR, "travel_plan")
    assert result == "travel_plan_v2", f"Expected 'travel_plan_v2', got '{result}'"
    print("  [PASS] travel_plan.py exists -> 'travel_plan_v2'")

    # Create _v2, should bump to _v3
    open(os.path.join(TEST_DIR, "travel_plan_v2.py"), "w").close()
    result = _next_version(TEST_DIR, "travel_plan")
    assert result == "travel_plan_v3", f"Expected 'travel_plan_v3', got '{result}'"
    print("  [PASS] travel_plan.py + _v2.py exist -> 'travel_plan_v3'")

    shutil.rmtree(TEST_DIR)
    print("  All version tests passed!")


async def test_full_pipeline_naming():
    print("\n=== TEST: Full pipeline — old params get meaningful names ===")
    # Temporarily patch scripts_dir
    if os.path.exists(TEST_DIR):
        shutil.rmtree(TEST_DIR)
    os.makedirs(TEST_DIR)

    import server
    original_dir_code = server.handle_execute_dynamic_script.__code__

    ws = MockWebSocket()

    # Simulate what Gemini actually sends (old params, no save_name)
    args = {
        "script_code": "print('hello')\n",
        "script_description": "Calculate driving time from Lawrence Kansas to Palo Alto California",
    }

    result_json = await handle_execute_dynamic_script(args, ws)
    result = json.loads(result_json)
    print(f"  Status: {result['status']}")
    print(f"  Script path: {result.get('script_path', 'N/A')}")

    # Check file was saved with a descriptive name (not 'script.py')
    script_path = result.get("script_path", "")
    filename = script_path.split("/")[-1] if script_path else ""
    print(f"  Filename: {filename}")

    assert filename != "script.py", f"File should NOT be named 'script.py', got '{filename}'"
    assert "script_description" not in filename, "Should not contain raw param name"
    print(f"  [PASS] File got descriptive name: {filename}")

    # Run again with same description — should get _v2
    ws2 = MockWebSocket()
    result2_json = await handle_execute_dynamic_script(args, ws2)
    result2 = json.loads(result2_json)
    path2 = result2.get("script_path", "")
    filename2 = path2.split("/")[-1] if path2 else ""
    print(f"  Second run filename: {filename2}")
    assert "_v2" in filename2, f"Second run should have _v2, got '{filename2}'"
    print(f"  [PASS] Second run auto-versioned: {filename2}")

    # Third run — should get _v3
    ws3 = MockWebSocket()
    result3_json = await handle_execute_dynamic_script(args, ws3)
    result3 = json.loads(result3_json)
    path3 = result3.get("script_path", "")
    filename3 = path3.split("/")[-1] if path3 else ""
    print(f"  Third run filename: {filename3}")
    assert "_v3" in filename3, f"Third run should have _v3, got '{filename3}'"
    print(f"  [PASS] Third run auto-versioned: {filename3}")

    # List what's on disk
    files = sorted(os.listdir(os.path.join(os.path.dirname(__file__), "..", "frontend", "public", "user_scripts")))
    print(f"\n  Files on disk: {files}")


async def main():
    print("=== Auto-Naming & Versioning Tests ===")
    test_slug_from_text()
    test_next_version()
    await test_full_pipeline_naming()
    print("\n=== ALL TESTS PASSED ===")


if __name__ == "__main__":
    asyncio.run(main())
