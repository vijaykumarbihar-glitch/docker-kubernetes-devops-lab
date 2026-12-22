import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer

PORT = int(os.getenv("PORT", "8080"))
APP_ENV = os.getenv("APP_ENV", "local")
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            self._respond(200, {"status": "healthy", "env": APP_ENV})
        elif self.path == "/ready":
            self._respond(200, {"status": "ready", "env": APP_ENV})
        else:
            self._respond(
                200,
                {
                    "service": "devops-lab-api",
                    "environment": APP_ENV,
                    "version": APP_VERSION,
                    "message": "Running securely inside a hardened non-root container!",
                },
            )

    def _respond(self, code, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        print(f"[{APP_ENV}] {self.address_string()} - {format % args}", flush=True)


if __name__ == "__main__":
    print(f"Starting devops-lab-api on port {PORT} ({APP_ENV})", flush=True)
    HTTPServer(("0.0.0.0", PORT), Handler).serve_forever()