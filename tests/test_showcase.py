import asyncio
import json
import unittest
from unittest.mock import patch

import showcase


class SimulatorTests(unittest.TestCase):
    def request(self, method, path, query=b"", headers=()):
        return asyncio.run(showcase.respond({"method": method, "path": path,
                            "query_string": query, "headers": list(headers)}))

    def test_only_public_assets(self):
        for path in ("/", "/lab.css", "/lab.js", "/healthz"):
            self.assertEqual(self.request("GET", path)[0], 200)
        for path in ("/.git/config", "/.sentinel/keys.json", "/showcase.py", "/api/run"):
            self.assertEqual(self.request("GET", path)[0], 404)

    def test_video_range(self):
        status, mime, body, _ = self.request("GET", "/replay.mp4", headers=[(b"range", b"bytes=0-9")])
        self.assertEqual((status, mime, len(body)), (206, "video/mp4", 10))

    def test_only_fixed_demo_inputs(self):
        with patch.object(showcase, "execute") as execute:
            for query in (b"shoppers=-1", b"shoppers=11", b"shoppers=7&other=yes", b"shoppers=7.2"):
                self.assertEqual(self.request("POST", "/api/run", query, [(b"x-sentinel-lab",b"1")])[0],400)
            self.assertEqual(self.request("POST", "/api/run", b"shoppers=4")[0],400)
            execute.assert_not_called()

    def test_isolated_end_to_end(self):
        status, _, body, _ = self.request("POST", "/api/run", b"shoppers=6", [(b"x-sentinel-lab",b"1")])
        self.assertEqual(status, 200)
        cold, lab, gate, fix = json.loads(body)["steps"]
        self.assertEqual(cold["sha256"],gate["sha256"])
        self.assertEqual(gate["incident"],lab["id"])
        self.assertEqual(gate["forecast"],3)
        self.assertEqual(gate["decision"],"BLOCK")
        self.assertEqual(fix["checks"][-1]["served"],6)
        self.assertTrue(fix["promoted"])
        self.assertNotIn(b"commit",body)
