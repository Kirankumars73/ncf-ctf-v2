import importlib.util
import json
import os
import threading
import unittest
from pathlib import Path
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from unittest.mock import patch

from app_server import ChallengeHandler


API_PATH = Path(__file__).resolve().parents[1] / "api" / "authenticate.py"
API_SPEC = importlib.util.spec_from_file_location("vercel_authenticate", API_PATH)
vercel_authenticate = importlib.util.module_from_spec(API_SPEC)
API_SPEC.loader.exec_module(vercel_authenticate)


class ChallengeEndpointTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), ChallengeHandler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.url = f"http://127.0.0.1:{cls.server.server_port}/api/authenticate"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def post_name(self, name):
        request = Request(
            self.url,
            data=json.dumps({"name": name}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            response = urlopen(request)
        except HTTPError as error:
            response = error
        status = response.status
        payload = json.loads(response.read())
        response.close()
        return status, payload

    def test_project_and_challenge_pages_are_served(self):
        for path, expected_text in (
            ("/", "NCF CTF Challenge"),
            ("/ctf%20g/index.html", "CyberSecurity"),
            ("/ctf%20g/last.html", "CYBERLOCK_0.1.3"),
        ):
            with self.subTest(path=path):
                with urlopen(f"http://127.0.0.1:{self.server.server_port}{path}") as response:
                    self.assertEqual(response.status, 200)
                    self.assertIn(expected_text, response.read().decode("utf-8"))

    def test_hub_links_to_challenge_entry_page(self):
        with urlopen(f"http://127.0.0.1:{self.server.server_port}/") as response:
            page = response.read().decode("utf-8")

        self.assertIn('href="ctf%20g/index.html"', page)

    def test_challenge_seven_reports_completion_to_shared_tracker(self):
        base_url = f"http://127.0.0.1:{self.server.server_port}"
        with urlopen(f"{base_url}/ctf%20g/last.html") as response:
            page = response.read().decode("utf-8")
        with urlopen(f"{base_url}/js/main.js") as response:
            tracker = response.read().decode("utf-8")

        self.assertIn('<script src="../js/main.js"></script>', page)
        self.assertIn("updateProgress('challenge7')", page)
        self.assertIn("'challenge7'", tracker)
        self.assertNotIn("TEST_FLAG", tracker)

    def test_python_sources_are_not_served(self):
        try:
            urlopen(f"http://127.0.0.1:{self.server.server_port}/ctf%20g/app_server.py")
        except HTTPError as error:
            self.assertEqual(error.code, 404)
            error.close()
        else:
            self.fail("Python source should not be served")

    @patch.dict(os.environ, {"CTF_FLAG": "TEST_FLAG"})
    def test_correct_name_receives_flag(self):
        status, payload = self.post_name("  kevin mitnick  ")

        self.assertEqual(status, 200)
        self.assertEqual(payload, {"flag": "TEST_FLAG"})

    @patch.dict(os.environ, {"CTF_FLAG": "TEST_FLAG"})
    def test_wrong_name_is_denied_without_flag(self):
        status, payload = self.post_name("not the answer")

        self.assertEqual(status, 401)
        self.assertNotIn("flag", payload)

    @patch.dict(os.environ, {}, clear=True)
    def test_missing_flag_is_reported_after_authentication(self):
        status, payload = self.post_name("Kevin Mitnick")

        self.assertEqual(status, 503)
        self.assertNotIn("flag", payload)


class VercelFunctionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), vercel_authenticate.handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.url = f"http://127.0.0.1:{cls.server.server_port}/api/authenticate"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def post_name(self, name):
        request = Request(
            self.url,
            data=json.dumps({"name": name}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            response = urlopen(request)
        except HTTPError as error:
            response = error
        status = response.status
        payload = json.loads(response.read())
        response.close()
        return status, payload

    @patch.dict(os.environ, {"CTF_FLAG": "TEST_FLAG"})
    def test_correct_name_receives_flag(self):
        status, payload = self.post_name("Kevin Mitnick")

        self.assertEqual(status, 200)
        self.assertEqual(payload, {"flag": "TEST_FLAG"})

    @patch.dict(os.environ, {"CTF_FLAG": "TEST_FLAG"})
    def test_wrong_name_is_denied_without_flag(self):
        status, payload = self.post_name("wrong answer")

        self.assertEqual(status, 401)
        self.assertNotIn("flag", payload)


if __name__ == "__main__":
    unittest.main()