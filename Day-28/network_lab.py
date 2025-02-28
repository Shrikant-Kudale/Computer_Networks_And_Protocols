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
