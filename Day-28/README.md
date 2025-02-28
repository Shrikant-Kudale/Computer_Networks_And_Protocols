# Day 28 — Capstone — Local Port Scanner, Subnet Calculator & HTTP Health Monitor

**Date:** February 28, 2025 (`2025-02-28`) · **Course:** Computer Networks · **Level:** Undergraduate lab notes

[← Day-27](../Day-27/README.md) | [Repository home](../README.md) | End of the 28-day series

---

## 1. Concepts and Theory

### Capstone overview
Today combines ideas from the whole month into three small tools.

1. **Port scanner** – tries a TCP connection to each port. `connect_ex()` returns `0` when the three-way handshake succeeds (port **open**); other codes mean closed or filtered. Only scan hosts and networks you own or are authorised to test.
2. **Subnet calculator** – uses `ipaddress` to report mask, network, broadcast, host range and counts (Days 9-10).
3. **HTTP health monitor** – requests a URL, records **status code** and **latency**, and classifies the service as UP / SLOW / DOWN (Days 22-23).

### Design tips
Use **timeouts** on every network call, handle exceptions, separate logic into functions, and keep demos on `127.0.0.1` so they are safe and repeatable.

### What you learned
Layers and encapsulation, addressing and subnetting, routing, TCP/UDP sockets, application protocols, and security basics.

## 2. Key Formulas

- Usable hosts = `2^(32 - prefix) - 2`
- Latency = `t_response - t_request` (use `time.perf_counter()`)
- Availability % = `successful checks / total checks * 100`
- Scan time (worst case) ≈ `ports * timeout` (sequential)

## 3. Worked Example

Scanning `127.0.0.1` ports `[22, 80, 443, 8080]` while a lab server listens on 8080 → open: `[8080]`.

Health check: status 200 in 12 ms → `UP`; status 200 in 900 ms → `SLOW`; connection refused → `DOWN`.

## 4. Python Lab — `network_lab.py`

Run it with `python network_lab.py` (Python 3.8+; the script uses only the standard library and talks only to `127.0.0.1` unless noted in its comments).

```python
"""Day-28: Capstone - local port scanner, subnet calculator and HTTP health monitor."""
import ipaddress
import socket
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer


def scan_ports(host, ports, timeout=0.3):
    """Return the ports that accept a TCP connection (only scan hosts you own!)."""
    open_ports = []
    for port in ports:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(timeout)
            if sock.connect_ex((host, port)) == 0:        # 0 = handshake succeeded
                open_ports.append(port)
    return open_ports


def subnet_calculator(cidr):
    """Summarise an IPv4 network."""
    net = ipaddress.ip_network(cidr, strict=False)
    hosts = max(net.num_addresses - 2, 0)
    return {"network": str(net.network_address), "mask": str(net.netmask),
            "broadcast": str(net.broadcast_address), "usable_hosts": hosts,
            "first_host": str(net.network_address + 1) if hosts else "-",
            "last_host": str(net.broadcast_address - 1) if hosts else "-"}


def health_check(url, slow_ms=500):
    """Fetch a URL and classify it as UP, SLOW or DOWN."""
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(url, timeout=3) as resp:
            status = resp.status
    except Exception as exc:                              # refused, timeout, HTTP error, ...
        return "DOWN", None, str(exc)
    latency = (time.perf_counter() - start) * 1000
    label = "UP" if status == 200 and latency < slow_ms else "SLOW"
    return label, status, f"{latency:.1f} ms"


class Ok(BaseHTTPRequestHandler):
    """Minimal service used as the monitored target."""

    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Length", "2")
        self.end_headers()
        self.wfile.write(b"OK")

    def log_message(self, *args):
        pass


def main():
    server = HTTPServer(("127.0.0.1", 0), Ok)
    port = server.server_port
    threading.Thread(target=server.serve_forever, daemon=True).start()

    print("=== Port scan of 127.0.0.1 ===")
    print(f"  scanned [22, 80, 443, {port}] -> open: {scan_ports('127.0.0.1', [22, 80, 443, port])}")

    print("\n=== Subnet calculator ===")
    for cidr in ("192.168.10.77/26", "10.0.0.0/30"):
        info = subnet_calculator(cidr)
        print(f"  {cidr}: " + ", ".join(f"{k}={v}" for k, v in info.items()))

    print("\n=== HTTP health monitor ===")
    for url in (f"http://127.0.0.1:{port}/", "http://127.0.0.1:9/"):
        label, status, detail = health_check(url)
        print(f"  {url:<26} {label:<5} status={status} {detail}")

    server.shutdown()
    server.server_close()


if __name__ == "__main__":
    main()
```

## 5. Practice Questions

1. Why is scanning other people's networks without permission a problem?
2. Make the scanner concurrent with `threading` or `concurrent.futures`. How does the worst-case time change?
3. Extend the monitor to alert after 3 consecutive failures.

---

[← Day-27](../Day-27/README.md) | [Repository home](../README.md) | End of the 28-day series

## Revision Notes

- Revision 1: Improved readability of the protocol description.
- Revision 2: Re-read the theory section and tightened the wording.
- Revision 3: Re-read the theory section and tightened the wording.
- Revision 4: Improved readability of the protocol description.
- Revision 5: Polished the summary and revision checklist.
