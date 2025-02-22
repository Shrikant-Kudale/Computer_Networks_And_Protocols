"""Day-22: A local http.server demonstrating methods, headers and status codes."""
import json
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer


class LabHandler(BaseHTTPRequestHandler):
    """Tiny HTTP/1.1 server with three routes."""
    protocol_version = "HTTP/1.1"          # enables keep-alive

    def log_message(self, *args):          # keep the console output clean
        pass

    def _reply(self, status, body, ctype="text/plain"):
        data = body.encode()
        self.send_response(status)         # status line: HTTP/1.1 <status> <reason>
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/":
            self._reply(200, "Hello from the lab server")
        elif self.path == "/json":
            self._reply(200, json.dumps({"layer": "application", "proto": "HTTP"}), "application/json")
        else:
            self._reply(404, "Not Found")

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length).decode()
        self._reply(201, f"Created resource with: {body}")


def fetch(url, data=None):
    """Return (status, content-type, body); HTTP errors are still responses."""
    req = urllib.request.Request(url, data=data)      # data present -> POST
    try:
        with urllib.request.urlopen(req, timeout=3) as resp:
            return resp.status, resp.headers.get("Content-Type"), resp.read().decode()
    except urllib.error.HTTPError as err:
        return err.code, err.headers.get("Content-Type"), err.read().decode()


def main():
    server = HTTPServer(("127.0.0.1", 0), LabHandler)
    base = f"http://127.0.0.1:{server.server_port}"
    threading.Thread(target=server.serve_forever, daemon=True).start()
    print("Server running at", base)

    requests = [("GET", "/", None), ("GET", "/json", None),
                ("GET", "/missing", None), ("POST", "/items", b"name=router")]
    print(f"\n{'Method':<7}{'Path':<10}{'Status':<8}{'Content-Type':<18}Body")
    for method, path, data in requests:
        status, ctype, body = fetch(base + path, data)
        print(f"{method:<7}{path:<10}{status:<8}{ctype:<18}{body}")

    server.shutdown()
    server.server_close()


if __name__ == "__main__":
    main()
