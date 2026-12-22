import asyncio
import json
from mcp import ClientSession
from mcp.client.stdio import stdio_client
from agent import PARAMS, ROOT


async def main():
    cases = json.loads((ROOT / "expected.json").read_text(encoding="utf-8"))
    async with stdio_client(PARAMS) as streams, ClientSession(*streams) as session:
        await session.initialize()
        assert {t.name for t in (await session.list_tools()).tools} == set(cases)
        outputs = {}
        for name, args in cases.items():
            reply = await session.call_tool(name, args)
            assert not reply.isError, reply.content
            outputs[name] = reply.structuredContent
            print(name, json.dumps(reply.structuredContent, ensure_ascii=False, indent=2))
        best = outputs["recommend_teaching_method"]["result"][0]
        assert best["method"] == "Case Study" and best["points"] == 80
        plan = outputs["design_learning_session"]
        assert plan["method"] == best["method"]
        assert sum(s["minutes"] for s in plan["stages"]) == 90
        data = outputs["evaluate_learning_effectiveness"]
        assert (data["control"]["gain"], data["experimental"]["gain"], data["difference"]) == (12, 25, 13)
        for name, patch in [
            ("recommend_teaching_method", {"learners": 0}),
            ("recommend_teaching_method", {"goal": "unknown"}),
            ("design_learning_session", {"topic": " "}),
            ("design_learning_session", {"method": "Debate", "minutes": 20}),
            ("evaluate_learning_effectiveness", {"control_pre": [50]}),
            ("evaluate_learning_effectiveness", {"experimental_post": [101, 60]}),
        ]:
            assert (await session.call_tool(name, cases[name] | patch)).isError
    print("PASS: 3 MCP tools, 6 validation checks")


if __name__ == "__main__":
    asyncio.run(main())
