import hmac
import json
import os
from http.server import BaseHTTPRequestHandler


MAX_REQUEST_BYTES = 1024


class handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _send_json(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        try:
            content_length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self._send_json(400, {"error": "Invalid request."})
            return

        if content_length <= 0 or content_length > MAX_REQUEST_BYTES:
            self._send_json(413, {"error": "Invalid request size."})
            return

        try:
            payload = json.loads(self.rfile.read(content_length))
        except (json.JSONDecodeError, UnicodeDecodeError):
            self._send_json(400, {"error": "Invalid request."})
            return

        expected_name = os.environ.get("CTF_AUTH_NAME", "Kevin Mitnick")
        name = payload.get("name") if isinstance(payload, dict) else None
        if not isinstance(name, str) or not hmac.compare_digest(
            name.strip().casefold(), expected_name.strip().casefold()
        ):
            self._send_json(401, {"error": "Authentication failed."})
            return

        flag = os.environ.get("CTF_FLAG")
        if not flag:
            self._send_json(503, {"error": "Challenge flag is not configured."})
            return

        self._send_json(200, {"flag": flag})