"""
agent.py — Full agentic loop for the Olist Analytics Agent.

Uses Gemini Interactions API (google-genai) with the tools built under
./tools/. The agent reasons, calls tools, interprets results,
and answers analytical questions from business stakeholders.

Usage:
    python -m venv venv
    source venv/bin/activate       # Linux/macOS
    # venv\\Scripts\\activate          # Windows
    pip install -r requirements.txt
    cp sample-env .env             # then edit .env with your API key
    python agent.py

    # Interactive REPL
    Enter your message: How many orders were placed in 2017?
"""
from tools import SYSTEM_PROMPT, tools

import json
import os
import sys

from dotenv import load_dotenv
from google import genai

load_dotenv()

# ── Gemini client ────────────────────────────────────────────────────────
API_KEY = os.environ.get("GOOGLE_API_KEY")
if not API_KEY:
    print("❌ GOOGLE_API_KEY is not set. Copy sample-env to .env and add your key.")
    print("   cp sample-env .env")
    sys.exit(1)

client = genai.Client(api_key=API_KEY)

MODEL = os.environ.get("MODEL", "gemini-2.5-flash-lite")

# ── Agent loop helpers ───────────────────────────────────────────────────


def identify_toolcall_requests(interaction):
    """Extract function_call steps from an interaction response."""
    requested_tool_calls = []
    if interaction is None:
        return requested_tool_calls
    for step in interaction.steps:
        if step.type == "function_call":
            requested_tool_calls.append(step)
    return requested_tool_calls


def run_toolcalls(toolcalls):
    """Execute a list of tool call requests and return formatted results."""
    tool_results = []
    for tool_request in toolcalls:
        tool_name = tool_request.name
        tool_args = tool_request.arguments or {}

        if tool_name not in tools:
            error_result = {"error": f"Unknown tool '{tool_name}'"}
            tool_results.append(
                {
                    "type": "function_result",
                    "name": tool_name,
                    "call_id": tool_request.id,
                    "result": [{"type": "text", "text": json.dumps(error_result)}],
                }
            )
            continue

        print(f"\n  🔧 Calling: {tool_name}({json.dumps(tool_args)})", flush=True)

        try:
            tool_fn = tools[tool_name]["fn"]
            tool_result = tool_fn(**tool_args)
        except Exception as exc:
            tool_result = {"error": f"Tool '{tool_name}' raised: {exc}"}

        tool_results.append(
            {
                "type": "function_result",
                "name": tool_name,
                "call_id": tool_request.id,
                "result": [{"type": "text", "text": json.dumps(tool_result)}],
            }
        )

    return tool_results


def run_interaction(input, system_prompt=SYSTEM_PROMPT, previous_interaction_id=None):
    """Send input to the model and loop until no more tool calls remain."""
    interaction = client.interactions.create(
        model=MODEL,
        input=input,
        tools=[tool["declaration"] for tool in tools.values()],
        previous_interaction_id=previous_interaction_id,
        system_instruction=system_prompt,
    )

    requested_tool_calls = identify_toolcall_requests(interaction)

    while len(requested_tool_calls) > 0:
        print(f"\n  📞 {len(requested_tool_calls)} tool call(s) requested", flush=True)
        tool_results = run_toolcalls(requested_tool_calls)

        interaction = client.interactions.create(
            model=MODEL,
            input=tool_results,
            previous_interaction_id=interaction.id,
            system_instruction=system_prompt,
        )

        requested_tool_calls = identify_toolcall_requests(interaction)

    return interaction


# ── Main REPL ────────────────────────────────────────────────────────────
def main():
    print("=" * 60)
    print("  🤖  Olist Analytics Agent")
    print(f"  Model: {MODEL}")
    print(f"  Tools: {len(tools)} registered")
    print("=" * 60)
    print()
    print('Type your question or "exit" to quit.')
    print('Examples: "How many orders in 2017?", "Why are deliveries slow in BA?"')
    print()

    previous_interaction_id = None

    while True:
        try:
            user_input = input("Enter your message: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n👋 Goodbye!")
            break

        if user_input.lower() in ("exit", "quit", "q"):
            print("👋 Goodbye!")
            break

        if not user_input:
            continue

        print()
        interaction = run_interaction(
            user_input,
            previous_interaction_id=previous_interaction_id,
        )
        previous_interaction_id = interaction.id
        print()

        if interaction.output_text:
            print(interaction.output_text, flush=True)
        else:
            print("(No output text returned.)", flush=True)

        print()


if __name__ == "__main__":
    main()
