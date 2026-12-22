"""CP4 agent. Groq proposes one call, MCP returns the authoritative result."""
import asyncio
import json
import os
import sys
from pathlib import Path

import httpx
from dotenv import dotenv_values
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parent
PARAMS = StdioServerParameters(command=sys.executable, args=[str(ROOT / "server.py")])


def settings():
    local = dotenv_values(ROOT / ".env", interpolate=False)
    key = (os.getenv("GROQ_API_KEY") or local.get("GROQ_API_KEY") or "").strip()
    model = (os.getenv("GROQ_MODEL") or local.get("GROQ_MODEL") or "").strip()
    return key, model or "llama-3.3-70b-versatile"


async def ask(tools, question, key, model, transport=None, *, history=(), lang="uk"):
    payload = {
        "model": model, "parallel_tool_calls": False, "stream": False, "temperature": 0,
        "messages": [
            {"role": "system", "content": "You help instructors in professional military education. Answer teaching questions directly. For ranking, plans or statistics use one matching tool. Never invent missing inputs. "
             "Use analysis for аналіз, argumentation for аргументація, reflection for рефлексія. "
             "Ask for missing required inputs. Preserve the topic. "
             + ("Reply in English." if lang == "en" else "Reply in Ukrainian.")},
            *history,
            {"role": "user", "content": question}],
        "tools": [{"type": "function", "function": {
            "name": t.name, "description": t.description, "parameters": t.inputSchema
        }} for t in tools],
    }
    async with httpx.AsyncClient(timeout=60, trust_env=False, transport=transport) as client:
        response = await client.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {key}"}, json=payload,
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]


async def main():
    key, model = settings()
    if not key:
        print("Додайте GROQ_API_KEY у локальний .env за зразком .env.example.")
        return
    print(f"Groq ({model}) отримає текст запиту. Лише відкриті або синтетичні дані.")
    question = input("Ваш запит > ").strip()
    if not question:
        return
    async with stdio_client(PARAMS) as streams, ClientSession(*streams) as session:
        await session.initialize()
        tools = (await session.list_tools()).tools
        try:
            message = await ask(tools, question, key, model)
            calls = message.get("tool_calls") or []
            if len(calls) != 1:
                print("MCP не викликано. Уточніть запит.", message.get("content", ""))
                return
            call = calls[0]["function"]
            name, args = call["name"], call["arguments"]
            args = json.loads(args)
            if name not in {t.name for t in tools} or not isinstance(args, dict):
                print("Некоректна пропозиція моделі.")
                return
            print("tools/call", name, args)
            result = await session.call_tool(name, args)
            if result.isError:
                print("Помилка MCP:", result.content)
            else:
                print(json.dumps(result.structuredContent, ensure_ascii=False, indent=2))
        except httpx.HTTPStatusError as error:
            code = error.response.status_code
            hint = {401: "Перевірте GROQ_API_KEY.", 403: "Перевірте дозволи моделі.",
                    404: "Перевірте GROQ_MODEL.", 429: "Перевірте ліміти та повторіть пізніше.",
                    400: "Перевірте модель і параметри запиту."}
            print(f"Groq HTTP {code}.", hint.get(code, "Повторіть запит пізніше."))
        except httpx.RequestError:
            print("Не вдалося з’єднатися з Groq. Перевірте доступ до інтернету.")
        except (ValueError, KeyError, TypeError, IndexError, AttributeError):
            print("Некоректний формат відповіді Groq. Перевірте модель та запит.")


if __name__ == "__main__":
    asyncio.run(main())
