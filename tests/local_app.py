"""A tiny local web app for testing the plugin without internet.

Routes:
  GET  /                -> 200 "ok"
  GET  /api/items/1     -> 200 {"id": 1}
  POST /api/login       -> 200 {"access_token": "token-<email>"} and counts logins
  GET  /api/me          -> 200 {"user": ...} with a valid Bearer token, else 401
  GET  /down            -> 503
"""

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path == "/":
            self.reply(200, "ok")
        elif self.path.startswith("/api/items/1"):
            self.reply(200, {"id": 1})
        elif self.path == "/api/me":
            auth = self.headers.get("Authorization", "")
            if auth.startswith("Bearer token-"):
                self.reply(200, {"user": auth.removeprefix("Bearer token-")})
            else:
                self.reply(401, {"error": "unauthorized"})
        elif self.path == "/down":
            self.reply(503, "down")
        else:
            self.reply(404, "not found")

    def do_POST(self) -> None:
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or "{}")
        if self.path == "/api/login":
            self.server.login_count += 1
            self.reply(200, {"access_token": f"token-{body.get('email')}"})
        else:
            self.reply(404, "not found")

    def reply(self, status: int, body) -> None:
        data = (json.dumps(body) if isinstance(body, dict) else body).encode()
        self.send_response(status)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args) -> None:  # keep test output quiet
        pass


def start_local_app() -> ThreadingHTTPServer:
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)  # port 0 = any free port
    server.login_count = 0
    server.url = f"http://127.0.0.1:{server.server_port}"
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server
