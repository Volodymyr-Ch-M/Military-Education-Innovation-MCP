"""Local browser host. Only explicit chat submissions go to Groq."""
import json
import threading
import webbrowser
from typing import Literal

import httpx
import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from mcp import ClientSession
from mcp.client.stdio import stdio_client
from pydantic import BaseModel, Field
from starlette.middleware.trustedhost import TrustedHostMiddleware

from agent import ROOT, PARAMS, ask, settings

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1"])
TOOLS = ("recommend_teaching_method", "design_learning_session", "evaluate_learning_effectiveness")


class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=4000)


class Query(BaseModel):
    lang: Literal["uk", "en"]
    tool: Literal["recommend_teaching_method", "design_learning_session",
                  "evaluate_learning_effectiveness"] | None = None
    args: dict = Field(default_factory=dict)
    question: str = Field(default="", max_length=4000)
    history: list[Message] = Field(default_factory=list, max_length=8)


@app.middleware("http")
async def local_only(request: Request, call_next):
    origin = request.headers.get("origin")
    if request.method == "POST" and (
        (origin and origin != f"http://{request.headers.get('host')}")
        or request.headers.get("content-type", "").split(";")[0] != "application/json"
    ):
        return JSONResponse({"detail": "origin"}, status_code=403)
    response = await call_next(request)
    response.headers["Content-Security-Policy"] = "default-src 'self'; frame-ancestors 'none'; base-uri 'none'"
    response.headers["Cache-Control"] = "no-store"
    return response


@app.get("/api/status")
def status():
    key, model = settings()
    return {"configured": bool(key), "model": model}


async def execute(session, query):
    name, args = query.tool, query.args
    if not name:
        if not query.question.strip():
            raise HTTPException(422, "input")
        key, model = settings()
        if not key:
            raise HTTPException(503, "key")
        tools = (await session.list_tools()).tools
        try:
            msg = await ask(tools, query.question, key, model,
                            history=[m.model_dump() for m in query.history], lang=query.lang)
            calls = msg.get("tool_calls") or []
            if not calls and isinstance(msg.get("content"), str) and msg["content"].strip():
                return {"answer": msg["content"]}
            if len(calls) != 1:
                raise ValueError()
            call = calls[0]["function"]
            name, args = call["name"], json.loads(call["arguments"])
            if name not in TOOLS or not isinstance(args, dict):
                raise ValueError()
        except httpx.HTTPStatusError as error:
            raise HTTPException(502, str(error.response.status_code)) from None
        except (httpx.RequestError, ValueError, AttributeError, IndexError, KeyError, TypeError):
            raise HTTPException(502, "provider") from None
    if name == TOOLS[1]:
        args["language"] = query.lang
    result = await session.call_tool(name, args)
    if result.isError:
        raise HTTPException(422, "input")
    return {"tool": name, "args": args, "data": result.structuredContent}


@app.post("/api/run")
async def run(query: Query):
    # Raise HTTP errors outside the SDK task groups.
    async with stdio_client(PARAMS) as streams, ClientSession(*streams) as session:
        await session.initialize()
        try:
            return await execute(session, query)
        except HTTPException as exc:
            failure = exc
    raise failure


app.mount("/", StaticFiles(directory=ROOT / "web", html=True), name="web")

if __name__ == "__main__":
    threading.Timer(1, webbrowser.open, args=["http://127.0.0.1:8765"]).start()
    uvicorn.run(app, host="127.0.0.1", port=8765, access_log=False)
