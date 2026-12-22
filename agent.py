"""Local CP4 agent. Ollama proposes one call, MCP returns the authoritative result."""
import asyncio
import json
import sys
from pathlib import Path

import httpx
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parent
PARAMS = StdioServerParameters(command=sys.executable, args=[str(ROOT / "server.py")])


async def ask(tools, question):
    payload = {
        "model": "llama3.2:3b", "stream": False, "options": {"temperature": 0},
        "messages": [
            {"role": "system", "content": "Choose one education tool. Never invent missing inputs. "
             "Use analysis for аналіз, argumentation for аргументація, reflection for рефлексія. "
             "For missing required inputs ask in Ukrainian. Keep topics in Ukrainian."},
            {"role": "user", "content": question}],
        "tools": [{"type": "function", "function": {
            "name": t.name, "description": t.description, "parameters": t.inputSchema
        }} for t in tools],
    }
    async with httpx.AsyncClient(timeout=180, trust_env=False) as client:
        response = await client.post("http://127.0.0.1:11434/api/chat", json=payload)
        response.raise_for_status()
        return response.json()["message"]


async def main():
    question = input("Ваш запит > ")
    async with stdio_client(PARAMS) as streams, ClientSession(*streams) as session:
        await session.initialize()
        tools = (await session.list_tools()).tools
        try:
            message = await ask(tools, question)
            calls = message.get("tool_calls") or []
            if len(calls) != 1:
                print("MCP не викликано. Уточніть запит.", message.get("content", ""))
                return
            call = calls[0]["function"]
            name, args = call["name"], call["arguments"]
            if name not in {t.name for t in tools} or not isinstance(args, dict):
                print("Некоректна пропозиція моделі.")
                return
            print("tools/call", name, args)
            result = await session.call_tool(name, args)
            if result.isError:
                print("Помилка MCP:", result.content)
            else:
                print(json.dumps(result.structuredContent, ensure_ascii=False, indent=2))
        except (httpx.HTTPError, ValueError, KeyError, TypeError) as error:
            print("Перевірте Ollama та llama3.2:3b:", error)


if __name__ == "__main__":
    asyncio.run(main())
