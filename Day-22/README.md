# Day 22 — HTTP/1.1 vs. HTTP/2 — Request/Response Methods, Headers & Status Codes (`http.server`)

**Date:** February 22, 2025 (`2025-02-22`) · **Course:** Computer Networks · **Level:** Undergraduate lab notes

[← Day-21](../Day-21/README.md) | [Repository home](../README.md) | [Day-23 →](../Day-23/README.md)

---

## 1. Concepts and Theory

### HTTP basics
HTTP is a stateless, text-based **request/response** protocol (application layer, usually TCP port 80/443).

### Request and response
```
GET /index.html HTTP/1.1        <- request line (method, path, version)
Host: example.com               <- headers
Accept: text/html

HTTP/1.1 200 OK                 <- status line
Content-Type: text/html         <- headers
Content-Length: 1234
<body>
```

### Methods
`GET` (read), `POST` (create/submit), `PUT` (replace), `PATCH` (partial update), `DELETE`, `HEAD` (headers only), `OPTIONS`. Safe methods do not change state; idempotent methods give the same result when repeated.

### Status code classes
**1xx** informational, **2xx** success (200 OK, 201 Created), **3xx** redirect (301, 302, 304), **4xx** client error (400, 401, 403, 404), **5xx** server error (500, 503).

### HTTP/1.1 vs. HTTP/2
| Feature | HTTP/1.1 | HTTP/2 |
|---|---|---|
| Format | Text | Binary frames |
| Concurrency | Multiple connections, head-of-line blocking | **Multiplexed streams** on one connection |
| Headers | Sent in full every time | **HPACK** compression |
| Push | No | Server push (rarely used today) |
| Persistent connections | Yes (keep-alive) | Always |

## 2. Key Formulas

- Page load with `n` objects over 1 connection, HTTP/1.1 (no pipelining): `n * (RTT + transfer)`
- Persistent HTTP saves `(n - 1)` TCP handshakes (`RTT` each)
- Response time ≈ `2 * RTT + transmission time` for a fresh non-persistent request

## 3. Worked Example

Fetching a page with 10 small objects, RTT = 50 ms, ignoring transfer time:
- Non-persistent HTTP/1.0: `10 * 2 * 50 = 1000 ms`
- Persistent HTTP/1.1: `50 (handshake) + 10 * 50 = 550 ms`
- HTTP/2 multiplexing: all requests in parallel after the handshake ≈ `100 ms`.

## 4. Python Lab — `network_lab.py`

Run it with `python network_lab.py` (Python 3.8+; the script uses only the standard library and talks only to `127.0.0.1` unless noted in its comments).

```python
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
```

## 5. Practice Questions

1. Which status code would a server send for an unknown URL? For a successful creation?
2. Why is `GET` called safe and idempotent while `POST` is neither?
3. Explain head-of-line blocking and how HTTP/2 reduces it.

---

[← Day-21](../Day-21/README.md) | [Repository home](../README.md) | [Day-23 →](../Day-23/README.md)

## Revision Notes

- Revision 1: Fixed minor typos and improved heading consistency.
- Revision 2: Cross-checked formulas against the lecture slides.
- Revision 3: Improved readability of the protocol description.
- Revision 4: Added a clarifying remark to the worked example.
- Revision 5: Reviewed code comments for clarity.
- Revision 6: Cross-checked formulas against the lecture slides.
- Revision 7: Re-read the theory section and tightened the wording.
