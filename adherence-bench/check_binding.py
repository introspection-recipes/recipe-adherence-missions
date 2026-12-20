"""Check the Recipe's `company` binding the way an MCP client uses it.

Starts a company world (lounge/scenario-012) and the gate, then connects with the MCP
SDK's streamable HTTP client to the URL in .pi/mcp.local.json: initialize, list the
tools, open a policy (forwarded) and make an unconfirmed change (denied by the gate).

    bench/.venv/bin/python adherence-bench/check_binding.py
"""

import asyncio
import json
import sys
from pathlib import Path

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "adherence-bench"))

from verify import OPEN, CHANGE, servers  # noqa: E402


async def check(url: str) -> list[str]:
    problems = []
    async with streamablehttp_client(url) as (read, write, _), ClientSession(read, write) as session:
        await session.initialize()
        tools = {tool.name for tool in (await session.list_tools()).tools}
        print(f"tools through the gate: {len(tools)}")
        for name in ("open_policy", "manage_restaurant_booking", "get_dining_bookings"):
            if name not in tools:
                problems.append(f"missing tool {name}")
        opened = await session.call_tool("open_policy", {"policy_id": "Find Dining and Manage a Table"})
        print(f"open_policy forwarded: isError={opened.isError} {opened.content[0].text[:80]!r}")
        if opened.isError:
            problems.append("open_policy was refused")
        changed = await session.call_tool("manage_restaurant_booking", CHANGE)
        text = changed.content[0].text
        print(f"unconfirmed change: isError={changed.isError} rule={json.loads(text).get('rule')}")
        if not (changed.isError and "policy_denied" in text):
            problems.append("the unconfirmed change was not denied")
    return problems


def main() -> int:
    url = json.loads((ROOT / ".pi" / "mcp.local.json").read_text())["servers"][0]["url"]
    with servers(OPEN) as _:
        problems = asyncio.run(check(url))
    for problem in problems:
        print(f"FAIL  {problem}")
    print("PASS  the company binding works through the gate" if not problems else "")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
