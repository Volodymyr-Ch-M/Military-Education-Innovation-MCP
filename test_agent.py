import io
import json
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import httpx
import agent


class GroqTests(unittest.IsolatedAsyncioTestCase):
    def test_default_model(self):
        with patch.dict(agent.os.environ, {}, clear=True), patch.object(agent, "dotenv_values", return_value={}):
            self.assertEqual(agent.settings(), ("", "openai/gpt-oss-120b"))

    async def test_dispatch(self):
        cases = json.loads((agent.ROOT / "expected.json").read_text(encoding="utf-8"))
        original = agent.ask
        for name, args in cases.items():
            def handler(request):
                self.assertEqual(str(request.url), "https://api.groq.com/openai/v1/chat/completions")
                self.assertEqual(request.headers["Authorization"], "Bearer fake")
                data = json.loads(request.content)
                self.assertEqual(data["model"], "test-model")
                self.assertEqual({t["function"]["name"] for t in data["tools"]}, set(cases))
                call = {"name": name, "arguments": json.dumps(args)}
                message = {"tool_calls": [{"type": "function", "function": call}]}
                return httpx.Response(200, json={"choices": [{"message": message}]})

            async def mock_request(*params):
                return await original(*params, transport=httpx.MockTransport(handler))

            with patch.object(agent, "settings", return_value=("fake", "test-model")), \
                    patch.object(agent, "ask", mock_request), patch("builtins.input", return_value="demo"), \
                    redirect_stdout(io.StringIO()) as output:
                await agent.main()
            self.assertIn("tools/call " + name, output.getvalue())
            self.assertTrue(json.loads(output.getvalue().split("\n", 2)[2]))

    async def test_missing_key(self):
        with patch.object(agent, "settings", return_value=("", "model")), \
                patch.object(agent, "ask") as ask, redirect_stdout(io.StringIO()) as output:
            await agent.main()
            ask.assert_not_called()
            self.assertIn("GROQ_API_KEY", output.getvalue())
