"""
tools/__init__.py — Combined tool registry.
Imports all tool modules and merges their `tools` dicts into one.
Agents import `tools` from here and get the full catalog.

Usage:
    from tools import tools

    result = tools["describe_dataset"]["fn"]()
"""

from tools.computation import tools as _comp
from tools.cross_segment import tools as _cross
from tools.exploration import tools as _exp
from tools.system_prompt import SYSTEM_PROMPT

tools = {}
tools.update(_exp)
tools.update(_comp)
tools.update(_cross)

# ── All tool names for reference ───────────────────────────────────────
TOOL_NAMES = sorted(tools.keys())

print(f"[tools] Registered {len(tools)} tools: {', '.join(TOOL_NAMES)}")
