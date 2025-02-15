# Day 15 — Transport Layer — Ports, Multiplexing & UDP Datagram Sockets (`socket`)

**Date:** February 15, 2025 (`2025-02-15`) · **Course:** Computer Networks · **Level:** Undergraduate lab notes

[← Day-14](../Day-14/README.md) | [Repository home](../README.md) | [Day-16 →](../Day-16/README.md)

---

## 1. Concepts and Theory

### Transport layer role
Provides **process-to-process** communication. IP delivers to a host; the transport layer delivers to the right **application** using **port numbers**.

### Ports
16-bit numbers: **well-known** 0-1023 (HTTP 80, HTTPS 443, DNS 53, SSH 22), **registered** 1024-49151, **dynamic/ephemeral** 49152-65535. A connection is identified by the **socket pair** (src IP, src port, dst IP, dst port, protocol).

### Multiplexing / demultiplexing
The sender *multiplexes* data from many applications into segments; the receiver *demultiplexes* them to sockets using the destination port.

### UDP
Connectionless, unreliable, no ordering, tiny 8-byte header (src port, dst port, length, checksum). Used by DNS, DHCP, streaming and games. In Python: `socket.socket(AF_INET, SOCK_DGRAM)`, `sendto()`, `recvfrom()`.

## 2. Key Formulas

- UDP header = 8 bytes: `"!HHHH"` (src port, dst port, length, checksum)
- UDP length = `8 + payload length`
- Number of possible ports = `2^16 = 65,536`
- Max UDP payload over IPv4 = `65,535 - 20 - 8 = 65,507` bytes

## 3. Worked Example

A DNS query uses UDP: client `192.168.1.10:54021` → server `8.8.8.8:53`. The server replies from port 53 back to port 54021, so the client OS hands the reply to the right program.

Two UDP sockets on ports 5001 and 5002 of the same host never mix messages – the port decides.

## 4. Python Lab — `network_lab.py`

Run it with `python network_lab.py` (Python 3.8+; the script uses only the standard library and talks only to `127.0.0.1` unless noted in its comments).

```python
"""Day-15: Port classes, UDP header and a local UDP echo (socket, threading)."""
import socket
import struct
import threading


def classify_port(port):
    """Return the IANA range a port number belongs to."""
    if port <= 1023:
        return "well-known"
    return "registered" if port <= 49151 else "dynamic/ephemeral"


def udp_header(src, dst, payload):
    """Pack the 8-byte UDP header (checksum left as 0 = not used)."""
    return struct.pack("!HHHH", src, dst, 8 + len(payload), 0)


def udp_server(ready, info, count):
    """Upper-case every datagram it receives; port 0 lets the OS pick a free port."""
    srv = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    srv.bind(("127.0.0.1", 0))
    info["port"] = srv.getsockname()[1]
    srv.settimeout(3)
    ready.set()
    try:
        for _ in range(count):
            data, addr = srv.recvfrom(1024)
            srv.sendto(data.upper(), addr)
    except socket.timeout:
        pass
    finally:
        srv.close()


def main():
    print("=== Port classes ===")
    for port in (22, 53, 3306, 51000):
        print(f"  port {port:>5}: {classify_port(port)}")

    payload = b"hello"
    print("\nUDP header for 54021 -> 53:", udp_header(54021, 53, payload).hex(" "))

    ready, info = threading.Event(), {}
    messages = [b"hello udp", b"computer networks", b"port demultiplexing"]
    thread = threading.Thread(target=udp_server, args=(ready, info, len(messages)))
    thread.start()
    ready.wait()                                  # wait until the server is bound

    client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    client.settimeout(2)
    print(f"\n=== UDP echo with server on port {info['port']} ===")
    for msg in messages:
        client.sendto(msg, ("127.0.0.1", info["port"]))
        reply, _ = client.recvfrom(1024)
        print(f"  sent {msg!r:<24} got {reply!r}")
    print("  client used ephemeral port", client.getsockname()[1])
    client.close()
    thread.join()


if __name__ == "__main__":
    main()
```

## 5. Practice Questions

1. Why does UDP need no connection setup, and what do applications give up?
2. Which part of the socket pair does the OS use to choose the receiving socket for UDP?
3. Classify ports 22, 3306 and 51000.

---

[← Day-14](../Day-14/README.md) | [Repository home](../README.md) | [Day-16 →](../Day-16/README.md)

## Revision Notes

- Revision 1: Added a clarifying remark to the worked example.
- Revision 2: Cross-checked formulas against the lecture slides.
- Revision 3: Polished the summary and revision checklist.
- Revision 4: Reviewed code comments for clarity.
- Revision 5: Re-read the theory section and tightened the wording.
- Revision 6: Reviewed code comments for clarity.
