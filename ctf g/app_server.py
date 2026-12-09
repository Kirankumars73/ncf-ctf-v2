import hmac
import json
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from flag_validation import verify_flag


ROOT = Path(__file__).resolve().parent.parent
EXPECTED_NAME = os.environ.get("CTF_AUTH_NAME", "Kevin Mitnick")
MAX_REQUEST_BYTES = 1024


class ChallengeHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def log_message(self, format, *args):
        pass

    def translate_path(self, path):
        translated = Path(super().translate_path(path)).resolve()
        try:
            relative_path = translated.relative_to(ROOT)
        except ValueError:
            return str(ROOT / "__not_found__")

        if any(part.startswith(".") or part == "__pycache__" for part in relative_path.parts):
            return str(ROOT / "__not_found__")
        if translated.suffix.lower() == ".py":
            return str(ROOT / "__not_found__")
        return str(translated)

    def _send_json(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path not in ("/api/authenticate", "/api/verify_flag"):
            self._send_json(404, {"error": "Not found."})
            return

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

        name = payload.get("name") if isinstance(payload, dict) else None
        if self.path == "/api/verify_flag":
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
            return

        if not isinstance(name, str) or not hmac.compare_digest(
            name.strip().casefold(), EXPECTED_NAME.strip().casefold()
        ):
            self._send_json(401, {"error": "Authentication failed."})
            return

        flag = os.environ.get("CTF_FLAG")
        if not flag:
            self._send_json(503, {"error": "Challenge flag is not configured."})
            return

        self._send_json(200, {"flag": flag})


def main():
    if not os.environ.get("CTF_FLAG"):
        raise SystemExit("Set CTF_FLAG in the environment before starting the challenge.")

    host = os.environ.get("CTF_HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer((host, port), ChallengeHandler)
    print(f"CyberLock is serving on http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()