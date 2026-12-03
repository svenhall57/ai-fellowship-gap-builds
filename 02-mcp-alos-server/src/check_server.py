"""Step 3 check: start the server and ask it what tools it has (discovery only).

Run from the project folder:  python src/check_server.py
It calls no tools, so it shows no results.
"""
import asyncio
import sys
from pathlib import Path

from mcp.client.session import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

SERVER = Path(__file__).resolve().parent / "hpr_stays_server.py"


async def main() -> None:
    params = StdioServerParameters(command=sys.executable, args=[str(SERVER)])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = (await session.list_tools()).tools
            print(f"Server is running. It offers {len(tools)} tools:\n")
            for tool in tools:
                print(f"- {tool.name}: {tool.description}\n")


asyncio.run(main())
