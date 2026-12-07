#!/usr/bin/env python3
"""Local mock training login portal ("Apex Training Portal") for CNS4001 Lab 5.

Zero external dependencies; runs strictly inside the isolated virtual lab
network so SET Site Cloner has an authorized fictional target to clone.
"""

from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import sys


LOGIN_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Apex Training Portal — Sign In</title>
  <style>
    * { box-sizing: border-box; }
    body {
      margin: 0;
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      background: #0f172a;
      color: #0f172a;
    }
    .card {
      width: 100%;
      max-width: 400px;
      background: #ffffff;
      border-radius: 12px;
      padding: 32px;
      box-shadow: 0 20px 45px rgba(0, 0, 0, 0.35);
    }
    .badge {
      display: inline-block;
      font-size: 12px;
      font-weight: 600;
      color: #1d4ed8;
      background: #dbeafe;
      padding: 4px 10px;
      border-radius: 999px;
      margin-bottom: 12px;
    }
    h1 {
      margin: 0 0 6px;
      font-size: 22px;
    }
    .subtitle {
      margin: 0 0 24px;
      font-size: 14px;
      color: #475569;
    }
    label {
      display: block;
      font-size: 13px;
      font-weight: 600;
      margin-bottom: 6px;
      color: #1e293b;
    }
    input[type="email"],
    input[type="password"] {
      width: 100%;
      padding: 10px 12px;
      margin-bottom: 16px;
      border: 1px solid #cbd5e1;
      border-radius: 8px;
      font-size: 14px;
    }
    input:focus {
      outline: 2px solid #2563eb;
      border-color: transparent;
    }
    button {
      width: 100%;
      padding: 11px 16px;
      background: #1d4ed8;
      color: #ffffff;
      border: none;
      border-radius: 8px;
      font-size: 15px;
      font-weight: 600;
      cursor: pointer;
    }
    button:hover {
      background: #1e40af;
    }
    .notice {
      margin-top: 18px;
      padding-top: 14px;
      border-top: 1px solid #e2e8f0;
      font-size: 12px;
      color: #64748b;
      text-align: center;
    }
  </style>
</head>
<body>
  <main class="card">
    <span class="badge">Fictional Training Environment</span>
    <h1>Apex Training Portal</h1>
    <p class="subtitle">Sign in to review your training account status.</p>
    <form method="POST" action="/login">
      <label for="username">Training Email</label>
      <input
        id="username"
        name="username"
        type="email"
        placeholder="student01@example.test"
        autocomplete="off"
        required
      >

      <label for="password">Password</label>
      <input
        id="password"
        name="password"
        type="password"
        placeholder="Enter training password"
        autocomplete="off"
        required
      >

      <button type="submit">Sign In</button>
    </form>
    <p class="notice">
      CNS4001 Lab 5 &bull; Authorized Local Simulation Only &bull; Use Dummy Credentials
    </p>
  </main>
</body>
</html>
"""


POST_RESPONSE_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Apex Training Portal — Submission Received</title>
  <style>
    body {
      margin: 0;
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      font-family: system-ui, -apple-system, sans-serif;
      background: #0f172a;
      color: #0f172a;
    }
    .card {
      max-width: 420px;
      background: #ffffff;
      border-radius: 12px;
      padding: 28px;
      text-align: center;
    }
    a {
      display: inline-block;
      margin-top: 14px;
      color: #1d4ed8;
      text-decoration: none;
      font-weight: 600;
    }
  </style>
</head>
<body>
  <main class="card">
    <h2>Apex Training Portal</h2>
    <p>Original mock portal received a form request (no real accounts exist).</p>
    <a href="/">Return to Sign In</a>
  </main>
</body>
</html>
"""


class ApexPortalHandler(BaseHTTPRequestHandler):
    """Serve the mock login page and log GET/POST timestamps for lab evidence."""

    def _send_html(self, status_code: int, body: str) -> None:
        payload = body.encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def _log_event(self, note: str = "") -> None:
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ua = self.headers.get("User-Agent", "-")
        extra = f" | {note}" if note else ""
        print(
            f"[{ts}] {self.client_address[0]} {self.command} {self.path} "
            f"| UA={ua}{extra}",
            flush=True,
        )

    def log_message(self, format: str, *args) -> None:
        # Suppress default stderr formatting in favor of structured _log_event output.
        return

    def do_HEAD(self) -> None:
        payload = LOGIN_HTML.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()

    def do_GET(self) -> None:
        if self.path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return
        self._log_event("Original portal page served")
        self._send_html(200, LOGIN_HTML)

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", "0") or 0)
        if length > 0:
            self.rfile.read(min(length, 4096))
        self._log_event(f"POST received (bytes={length})")
        self._send_html(200, POST_RESPONSE_HTML)


def main() -> None:
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    server = ThreadingHTTPServer(("0.0.0.0", port), ApexPortalHandler)
    print(
        f"[*] Apex Training Portal listening on http://0.0.0.0:{port}/ "
        "(Press Ctrl+C to stop)",
        flush=True,
    )
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[*] Stopping Apex Training Portal.", flush=True)
        server.server_close()


if __name__ == "__main__":
    main()
