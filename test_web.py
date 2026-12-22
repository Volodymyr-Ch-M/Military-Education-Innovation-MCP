import json
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from webapp import app, ROOT, TOOLS


class WebTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app, base_url="http://127.0.0.1:8765")
        self.addCleanup(self.client.close)
        self.cases = json.loads((ROOT / "expected.json").read_text(encoding="utf8"))

    def test_local(self):
        with patch("webapp.ask") as cloud:
            for name, args in self.cases.items():
                r = self.client.post("/api/run", json={"lang": "en", "tool": name, "args": args})
                self.assertEqual(r.status_code, 200)
                data = r.json()["data"]
                if name == TOOLS[0]:
                    self.assertEqual(data["result"][0]["points"], 80)
                elif name == TOOLS[1]:
                    self.assertIn("Opening task", data["stages"][0]["activity"])
                    self.assertEqual(sum(s["minutes"] for s in data["stages"]), 90)
                else:
                    self.assertEqual(data["difference"], 13)
            cloud.assert_not_called()

    def test_static_and_origin(self):
        for url in ["/", "/app.js", "/style.css", "/compass.js"]:
            self.assertEqual(self.client.get(url).status_code, 200)
        self.assertEqual(self.client.get("/.env").status_code, 404)
        r = self.client.post("/api/run", json={}, headers={"origin": "https://example.org"})
        self.assertEqual(r.status_code, 403)

    def test_chat(self):
        q = {"lang": "uk", "question": "План", "history": [{"role": "user", "content": "90 хв"}]}
        with patch("webapp.settings", return_value=("", "model")):
            self.assertEqual(self.client.post("/api/run", json=q).status_code, 503)
        with patch("webapp.settings", return_value=("fake-key", "model")), patch("webapp.ask") as ask:
            self.assertNotIn("fake-key", self.client.get("/api/status").text)
            ask.return_value = {"content": "Яка тема?"}
            self.assertEqual(self.client.post("/api/run", json=q).json()["answer"], "Яка тема?")
            self.assertEqual(ask.call_args.kwargs["history"], q["history"])
            call = {"name": TOOLS[1], "arguments": json.dumps(self.cases[TOOLS[1]])}
            ask.return_value = {"tool_calls": [{"function": call}]}
            data = self.client.post("/api/run", json=q).json()["data"]
            self.assertIn("Вхідне", data["stages"][0]["activity"])
            call["name"] = "unknown"
            self.assertEqual(self.client.post("/api/run", json=q).status_code, 502)

    def test_invalid(self):
        q = {"lang": "uk", "tool": TOOLS[0], "args": {"goal": "unknown"}}
        self.assertEqual(self.client.post("/api/run", json=q).status_code, 422)
