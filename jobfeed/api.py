"""Small standard-library HTTP API for searching the job feed."""
from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from .feed import load, search


class JobFeedHandler(BaseHTTPRequestHandler):
    """Handle GET /jobs requests."""

    def do_GET(self) -> None:  # noqa: N802 - required by BaseHTTPRequestHandler
        parsed = urlparse(self.path)
        if parsed.path != "/jobs":
            self._send_json(404, {"error": "Not found. Use GET /jobs."})
            return

        params = parse_qs(parsed.query)
        city = self._first(params, "city")
        query = self._first(params, "q")
        fresher_value = self._first(params, "fresher_only", "true").casefold()
        if fresher_value not in {"true", "false", "1", "0", "yes", "no"}:
            self._send_json(400, {"error": "fresher_only must be true or false."})
            return

        try:
            jobs = search(load(), city=city, role_contains=query,
                          fresher_only=fresher_value in {"true", "1", "yes"})
        except (OSError, json.JSONDecodeError) as error:
            self._send_json(500, {"error": f"Unable to load job data: {error}"})
            return
        self._send_json(200, {"count": len(jobs), "jobs": jobs})

    @staticmethod
    def _first(params: dict[str, list[str]], key: str, default: str = "") -> str:
        return params.get(key, [default])[0].strip()

    def _send_json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)


def main() -> None:
    server = ThreadingHTTPServer(("127.0.0.1", 8000), JobFeedHandler)
    print("Job feed API running at http://127.0.0.1:8000")
    print("Example: http://127.0.0.1:8000/jobs?city=Pune&q=analyst")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\\nShutting down job feed API...")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
