import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory

from ops_helper.checks import Target, check
from ops_helper.cli import main, render_table
from ops_helper.config import ConfigError, load_targets


class _H(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200 if self.path == "/healthz" else 503)
        self.end_headers()

    def log_message(self, *a):
        pass


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = HTTPServer(("127.0.0.1", 0), _H)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.srv.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def test_check_ok_and_failing(self):
        self.assertTrue(check(Target("a", self.base + "/healthz")).ok)
        r = check(Target("b", self.base + "/broken"))
        self.assertFalse(r.ok)
        self.assertEqual(r.status, 503)

    def test_config_defaults_and_tags(self):
        with TemporaryDirectory() as d:
            p = Path(d) / "t.json"
            p.write_text(json.dumps({"defaults": {"timeout_s": 2}, "targets": [{"name": "a", "url": "http://x", "tags": ["prod"]}, {"name": "b", "url": "http://y"}]}))
            self.assertEqual([t.name for t in load_targets(p, "prod")], ["a"])
            self.assertEqual(load_targets(p)[1].timeout_s, 2.0)
            p.write_text("{nope")
            with self.assertRaises(ConfigError):
                load_targets(p)

    def test_main_exit_code(self):
        with TemporaryDirectory() as d:
            p = Path(d) / "t.json"
            p.write_text(json.dumps({"targets": [{"name": "a", "url": self.base + "/healthz"}]}))
            self.assertEqual(main(["-c", str(p), "--json"]), 0)

    def test_table(self):
        out = render_table([check(Target("svc", self.base + "/healthz"))])
        self.assertIn("svc", out)
        self.assertTrue(out.startswith("NAME"))


if __name__ == "__main__":
    unittest.main()
