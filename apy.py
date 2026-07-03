import os
import sys
import json
import urllib.request
import urllib.error
from http.server import HTTPServer, BaseHTTPRequestHandler

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

PORT = 8000
GEMINI_BASE = "https://generativelanguage.googleapis.com/v1beta/models"

def get_api_key():
    key = os.environ.get("GOOGLE_API_KEY")
    if not key:
        print("\n[ERROR] GOOGLE_API_KEY environment variable is not set.")
        print("Set it with: export GOOGLE_API_KEY='your_api_key_here'")
        sys.exit(1)
    return key

def proxy_request(url, body):
    data = json.dumps(body).encode()
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()

class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        print(f"  {self.address_string()} - {format % args}")

    def send_json(self, status, data):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", len(body))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            try:
                with open(os.path.join(SCRIPT_DIR, "index.html"), "rb") as f:
                    content = f.read()
                self.send_response(200)
                self.send_header("Content-Type", "text/html")
                self.send_header("Content-Length", len(content))
                self.end_headers()
                self.wfile.write(content)
            except FileNotFoundError:
                self.send_json(404, {"error": "index.html not found"})
        else:
            self.send_json(404, {"error": "Not found"})

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length))
        api_key = get_api_key()

        if self.path == "/api/generate":
            model = body.pop("model", "gemini-2.5-flash")
            url = f"{GEMINI_BASE}/{model}:generateContent?key={api_key}"
            status, resp = proxy_request(url, body)
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", len(resp))
            self.end_headers()
            self.wfile.write(resp)

        elif self.path == "/api/image":
            url = f"{GEMINI_BASE}/imagen-4.0-generate-001:predict?key={api_key}"
            status, resp = proxy_request(url, body)
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", len(resp))
            self.end_headers()
            self.wfile.write(resp)

        else:
            self.send_json(404, {"error": "Not found"})

if __name__ == "__main__":
    get_api_key()  # Fail fast if key is missing
    server = HTTPServer(("localhost", PORT), Handler)
    print(f"\n CloserEngine server running at http://localhost:{PORT}")
    print(" Press Ctrl+C to stop.\n")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n Server stopped.")
