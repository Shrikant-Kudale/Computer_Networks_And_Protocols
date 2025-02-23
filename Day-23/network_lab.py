"""Day-23: REST client basics - JSON over HTTP using urllib.request and json."""
import json
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

STORE = {1: {"id": 1, "name": "router"}}


class Api(BaseHTTPRequestHandler):
    """In-memory REST service for /api/items."""

    def log_message(self, *args):
        pass

    def _send(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)       # HTTP/1.0 style: connection close ends the body

    def _item_id(self):
        tail = self.path.rstrip("/").split("/")[-1]
        return int(tail) if tail.isdigit() else None

    def _body(self):
        return json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")

    def do_GET(self):
        item_id = self._item_id()
        if item_id is None:
            return self._send(200, list(STORE.values()))
        self._send(200, STORE[item_id]) if item_id in STORE else self._send(404, {"error": "not found"})

    def do_POST(self):
        new_id = max(STORE, default=0) + 1
        self._send(201, STORE.setdefault(new_id, {"id": new_id, **self._body()}))

    def do_PUT(self):
        item_id = self._item_id()
        if item_id not in STORE:
            return self._send(404, {"error": "not found"})
        STORE[item_id] = {"id": item_id, **self._body()}
        self._send(200, STORE[item_id])

    def do_DELETE(self):
        item_id = self._item_id()
        gone = STORE.pop(item_id, None)
        self._send(200, {"deleted": item_id}) if gone else self._send(404, {"error": "not found"})


def call(base, method, path, payload=None):
    """Send a JSON request and return (status, decoded JSON)."""
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(base + path, data=data, method=method,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=3) as resp:
            return resp.status, json.loads(resp.read())
    except urllib.error.HTTPError as err:
        return err.code, json.loads(err.read())


def main():
    server = HTTPServer(("127.0.0.1", 0), Api)
    base = f"http://127.0.0.1:{server.server_port}"
    threading.Thread(target=server.serve_forever, daemon=True).start()

    steps = [("GET", "/api/items", None), ("POST", "/api/items", {"name": "switch"}), ("GET", "/api/items/2", None),
             ("PUT", "/api/items/2", {"name": "firewall"}), ("DELETE", "/api/items/2", None), ("GET", "/api/items/2", None)]
    for method, path, payload in steps:
        status, result = call(base, method, path, payload)
        print(f"{method:<6} {path:<14} -> {status} {result}")
    server.shutdown()


if __name__ == "__main__":
    main()
