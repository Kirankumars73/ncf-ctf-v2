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
VERIFY_API_PATH = Path(__file__).resolve().parents[1] / "api" / "verify_flag.py"
VERIFY_API_SPEC = importlib.util.spec_from_file_location("vercel_verify_flag", VERIFY_API_PATH)
vercel_verify_flag = importlib.util.module_from_spec(VERIFY_API_SPEC)
VERIFY_API_SPEC.loader.exec_module(vercel_verify_flag)

TEST_CHALLENGE_FLAGS = {
    f"challenge{number}": f"TEST_FLAG_{number}" for number in range(1, 7)
}
TEST_CHALLENGE_FLAGS_JSON = json.dumps(TEST_CHALLENGE_FLAGS)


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

    def test_challenge_seven_flag_page_records_completion_after_submission(self):
        base_url = f"http://127.0.0.1:{self.server.server_port}"
        with urlopen(f"{base_url}/ctf%20g/business.html") as response:
            business_page = response.read().decode("utf-8")
        with urlopen(f"{base_url}/ctf%20g/flag.html") as response:
            flag_page = response.read().decode("utf-8")
        with urlopen(f"{base_url}/ctf%20g/last.html") as response:
            last_page = response.read().decode("utf-8")
        with urlopen(f"{base_url}/js/main.js") as response:
            tracker = response.read().decode("utf-8")

        self.assertIn('href="flag.html"', business_page)
        self.assertIn('<details id="flag-entry"', flag_page)
        self.assertIn('id="flag-input"', flag_page)
        self.assertIn("checkFlag('challenge7'", flag_page)
        self.assertIn("updateProgress('challenge7')", flag_page)
        self.assertNotIn("updateProgress('challenge7')", last_page)
        self.assertIn("'challenge7'", tracker)
        self.assertNotIn("TEST_FLAG", tracker)

    def test_browser_tracker_does_not_contain_challenge_answers(self):
        with urlopen(f"http://127.0.0.1:{self.server.server_port}/js/main.js") as response:
            tracker = response.read().decode("utf-8")

        for flag in (
            "NCF{1nsp3ct_3l3m3nt_pr0}", "NCF{c0ns0l3_m4st3r_2024}",
            "NCF{c00k13_m0nst3r}", "NCF{sweden}",
            "NCF{st3g0_m4st3r_2024}", "NCF{b4s64_d3c0d3r}",
        ):
            self.assertNotIn(flag, tracker)

        self.assertIn("/api/verify_flag", tracker)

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

    @patch.dict(os.environ, {"CHALLENGE_FLAGS": TEST_CHALLENGE_FLAGS_JSON})
    def test_local_verifier_accepts_correct_flag(self):
        status, payload = self.post_flag("challenge1", "TEST_FLAG_1")

        self.assertEqual(status, 200)
        self.assertEqual(payload, {"correct": True})

    @patch.dict(os.environ, {"CHALLENGE_FLAGS": TEST_CHALLENGE_FLAGS_JSON})
    def test_local_verifier_rejects_wrong_flag(self):
        status, payload = self.post_flag("challenge1", "wrong")

        self.assertEqual(status, 401)
        self.assertEqual(payload, {"correct": False})

    @patch.dict(os.environ, {"CTF_FLAG": "TEST_FLAG_7"})
    def test_local_verifier_accepts_challenge_seven_flag(self):
        status, payload = self.post_flag("challenge7", "TEST_FLAG_7")

        self.assertEqual(status, 200)
        self.assertEqual(payload, {"correct": True})

    @patch.dict(os.environ, {"CTF_FLAG": "TEST_FLAG_7"})
    def test_local_verifier_rejects_wrong_challenge_seven_flag(self):
        status, payload = self.post_flag("challenge7", "wrong")

        self.assertEqual(status, 401)
        self.assertEqual(payload, {"correct": False})

    def post_flag(self, challenge, flag):
        request = Request(
            self.url.replace("/api/authenticate", "/api/verify_flag"),
            data=json.dumps({"challenge": challenge, "flag": flag}).encode("utf-8"),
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


class VercelFlagVerificationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), vercel_verify_flag.handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.url = f"http://127.0.0.1:{cls.server.server_port}/api/verify_flag"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def post_flag(self, challenge, flag):
        request = Request(
            self.url,
            data=json.dumps({"challenge": challenge, "flag": flag}).encode("utf-8"),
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

    @patch.dict(os.environ, {"CHALLENGE_FLAGS": TEST_CHALLENGE_FLAGS_JSON})
    def test_vercel_function_accepts_correct_flag(self):
        status, payload = self.post_flag("challenge4", "TEST_FLAG_4")

        self.assertEqual(status, 200)
        self.assertEqual(payload, {"correct": True})

    @patch.dict(os.environ, {"CHALLENGE_FLAGS": TEST_CHALLENGE_FLAGS_JSON})
    def test_vercel_function_rejects_wrong_flag(self):
        status, payload = self.post_flag("challenge4", "wrong")

        self.assertEqual(status, 401)
        self.assertEqual(payload, {"correct": False})

    @patch.dict(os.environ, {"CTF_FLAG": "TEST_FLAG_7"})
    def test_vercel_function_accepts_challenge_seven_flag(self):
        status, payload = self.post_flag("challenge7", "TEST_FLAG_7")

        self.assertEqual(status, 200)
        self.assertEqual(payload, {"correct": True})

    @patch.dict(os.environ, {}, clear=True)
    def test_vercel_function_requires_challenge_flags(self):
        status, payload = self.post_flag("challenge1", "anything")

        self.assertEqual(status, 503)
        self.assertNotIn("correct", payload)


if __name__ == "__main__":
    unittest.main()