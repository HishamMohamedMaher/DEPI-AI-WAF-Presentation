"""Lightweight mock upstream backend (port 3000) for local WAF testing.

Simulates OWASP Juice Shop or upstream web services when Docker is not running.
Returns 200 OK with JSON responses for any endpoint.
"""

from __future__ import annotations

import argparse
from http.server import BaseHTTPRequestHandler, HTTPServer
import json


class MockBackendHandler(BaseHTTPRequestHandler):
    """Simple HTTP request handler that accepts any request and returns 200 OK."""

    def do_GET(self):
        self._respond()

    def do_POST(self):
        self._respond()

    def do_PUT(self):
        self._respond()

    def do_DELETE(self):
        self._respond()

    def _respond(self):
        content_length = int(self.headers.get("Content-Length", 0))
        _ = self.rfile.read(content_length) if content_length > 0 else b""

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Server", "Mock-JuiceShop/1.0")
        self.end_headers()

        response = {
            "status": "success",
            "message": "Upstream mock server processed the request",
            "path": self.path,
        }
        self.wfile.write(json.dumps(response).encode("utf-8"))

    def log_message(self, format, *args):
        # Concise logging
        print(f"[MockUpstream :3000] {self.command} {self.path} -> 200 OK")


def run(host: str = "127.0.0.1", port: int = 3000):
    server = HTTPServer((host, port), MockBackendHandler)
    print(f"Mock upstream server running at http://{host}:{port}")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down mock server.")
        server.server_close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Mock Upstream Server for WAF testing")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=3000)
    args = parser.parse_args()
    run(args.host, args.port)
