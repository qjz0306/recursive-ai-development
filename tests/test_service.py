import io
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import application


class Service(unittest.TestCase):
    def request(self, data=None, url="/api/solve"):
        payload = json.dumps(data).encode()
        env = dict(PATH_INFO=url, CONTENT_TYPE="application/json", CONTENT_LENGTH=str(len(payload)),
                   REQUEST_METHOD="GET" if data is None else "POST")
        env["wsgi.input"] = io.BytesIO(payload)
        status = []
        raw = b"".join(application(env, lambda code, headers: status.append(code)))
        return int(status[0][:3]), raw

    def test_default_and_alternative(self):
        for i, cuts in enumerate(([2, 5], [2, 4, 6])):
            status, raw = self.request({"plan": i})
            result = json.loads(raw)
            self.assertEqual(status, 200)
            self.assertEqual(result["cuts"], cuts)
            self.assertEqual(result["values"]["R"], "1107")
            self.assertEqual(len(result["plans"]), 2)
            self.assertEqual(result["calendar"][-1]["end"], 192)

    def test_paths(self):
        data = {"project": dict(C=48, T=48, f=0, locked=True), "plan": 1}
        for i in range(2):
            result = json.loads(self.request(dict(data, path=i))[1])
            self.assertEqual(result["cuts"], [i + 1])
        for k, n in (("A", 0), ("B", 5), ("One", 7), ("R", 8)):
            self.assertEqual(json.loads(self.request({"policy": k})[1])["plans"][0]["n"], n)

    def test_bounds_and_assets(self):
        for bad in ({"policy": "other"}, {"path": -1}, {"plan": 10}, [],
                    {"project": {"g": "1e999999"}}, {"project": {"C": 1001, "T": 2000}}):
            self.assertEqual(self.request(bad)[0], 400)
        self.assertEqual(self.request(url="/../.env")[0], 404)
        for file in ("", "style.css", "app.js", "icon.svg", "health", "model.md", "README.md"):
            self.assertEqual(self.request(url="/" + file)[0], 200)
