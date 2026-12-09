import json
import sys
from http.server import BaseHTTPRequestHandler
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ctf g"))
from flag_validation import verify_flag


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

        challenge = payload.get("challenge") if isinstance(payload, dict) else None
        flag = payload.get("flag") if isinstance(payload, dict) else None
        if not isinstance(challenge, str) or not isinstance(flag, str):
            self._send_json(400, {"error": "Invalid request."})
            return

        is_correct = verify_flag(challenge, flag)
        if is_correct is None:
            self._send_json(503, {"error": "Challenge flags are not configured."})
        elif is_correct:
            self._send_json(200, {"correct": True})
        else:
            self._send_json(401, {"correct": False})