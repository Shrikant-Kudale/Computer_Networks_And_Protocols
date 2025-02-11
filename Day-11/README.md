# Day 11 — Address Resolution Protocol (ARP), ICMP Ping & Traceroute Mechanics

**Date:** February 11, 2025 (`2025-02-11`) · **Course:** Computer Networks · **Level:** Undergraduate lab notes

[← Day-10](../Day-10/README.md) | [Repository home](../README.md) | [Day-12 →](../Day-12/README.md)

---

## 1. Concepts and Theory

### ARP – IP to MAC
A host that knows a destination **IP** but not its **MAC** broadcasts an **ARP request** ("Who has 192.168.1.1?") to `FF:FF:FF:FF:FF:FF`. The owner replies with a unicast **ARP reply**. Results are cached in the ARP table. ARP packets are 28 bytes for IPv4 over Ethernet.

### ICMP – control and diagnostics
ICMP rides inside IP (protocol 1). Common types: **8/0** Echo Request/Reply (ping), **3** Destination Unreachable, **11** Time Exceeded, **5** Redirect.

### Ping
Sends Echo Requests and measures round-trip time from the Echo Replies.

### Traceroute
Sends probes with TTL = 1, 2, 3 …. Each router decrements TTL; the router where it reaches 0 drops the packet and returns **ICMP Time Exceeded**, revealing itself. The destination answers with an Echo Reply (or Port Unreachable for UDP probes).

## 2. Key Formulas

- ARP packet = `28` bytes: `"!HHBBH6s4s6s4s"`
- ICMP echo header = `8` bytes: `"!BBHHH"` (type, code, checksum, id, seq)
- RTT = `t_reply_received - t_request_sent`
- Hops to destination = smallest TTL that yields an Echo Reply

## 3. Worked Example

ARP request for `192.168.1.1` from `00:1A:2B:3C:4D:5E` / `192.168.1.10`:
- Ethernet dst = `FF:FF:FF:FF:FF:FF`, ARP opcode = 1, target MAC = `00:00:00:00:00:00`

Traceroute to a host 4 hops away: TTL 1, 2, 3 each produce Time Exceeded from routers R1, R2, R3; TTL 4 reaches the destination.

## 4. Python Lab — `network_lab.py`

Run it with `python network_lab.py` (Python 3.8+; the script uses only the standard library and talks only to `127.0.0.1` unless noted in its comments).

```python
"""Day-11: ARP packet, ICMP echo packet and a simulated traceroute (no raw sockets)."""
import socket
import struct

ARP_FMT = "!HHBBH6s4s6s4s"       # 28-byte ARP packet for IPv4 over Ethernet


def mac_bytes(mac):
    """'00:1A:2B:3C:4D:5E' -> 6 raw bytes."""
    return bytes(int(part, 16) for part in mac.split(":"))


def build_arp(opcode, sha, spa, tha, tpa):
    """Pack an ARP request (opcode 1) or reply (opcode 2)."""
    return struct.pack(ARP_FMT, 1, 0x0800, 6, 4, opcode, mac_bytes(sha),
                       socket.inet_aton(spa), mac_bytes(tha), socket.inet_aton(tpa))


def parse_arp(raw):
    """Unpack an ARP packet into readable values."""
    _, _, _, _, op, sha, spa, tha, tpa = struct.unpack(ARP_FMT, raw)
    fmt = lambda m: ":".join(f"{b:02X}" for b in m)
    return {"op": "request" if op == 1 else "reply", "sender_mac": fmt(sha),
            "sender_ip": socket.inet_ntoa(spa), "target_mac": fmt(tha),
            "target_ip": socket.inet_ntoa(tpa)}


def icmp_checksum(data):
    """Internet checksum used by ICMP."""
    if len(data) % 2:
        data += b"\x00"
    total = sum((data[i] << 8) | data[i + 1] for i in range(0, len(data), 2))
    while total >> 16:
        total = (total & 0xFFFF) + (total >> 16)
    return ~total & 0xFFFF


def build_echo_request(ident, seq, payload=b"lab-ping"):
    """ICMP type 8 (echo request) with a valid checksum."""
    header = struct.pack("!BBHHH", 8, 0, 0, ident, seq)
    chk = icmp_checksum(header + payload)
    return struct.pack("!BBHHH", 8, 0, chk, ident, seq) + payload


def simulate_traceroute(path, max_ttl=8):
    """Each TTL expires one hop further along the (simulated) path."""
    for ttl in range(1, max_ttl + 1):
        if ttl < len(path):
            print(f"  TTL={ttl}: ICMP Time Exceeded from {path[ttl - 1]}")
        else:
            print(f"  TTL={ttl}: Echo Reply from {path[-1]}  (destination reached)")
            break


def main():
    req = build_arp(1, "00:1A:2B:3C:4D:5E", "192.168.1.10", "00:00:00:00:00:00", "192.168.1.1")
    print("ARP request length:", len(req), "bytes ->", parse_arp(req))
    rep = build_arp(2, "AA:BB:CC:DD:EE:FF", "192.168.1.1", "00:1A:2B:3C:4D:5E", "192.168.1.10")
    print("ARP reply         :", parse_arp(rep))

    echo = build_echo_request(ident=0x42, seq=1)
    print("\nICMP echo request :", echo.hex(" "))
    print("Checksum valid    :", icmp_checksum(echo) == 0)

    print("\nSimulated traceroute to 203.0.113.9:")
    simulate_traceroute(["192.168.1.1", "10.20.0.1", "172.16.5.1", "203.0.113.9"])


if __name__ == "__main__":
    main()
```

## 5. Practice Questions

1. Why is an ARP request broadcast but an ARP reply unicast?
2. Which ICMP type does `ping` receive when the target is down and the last router cannot deliver?
3. Why do some routers show `* * *` in traceroute output?

---

[← Day-10](../Day-10/README.md) | [Repository home](../README.md) | [Day-12 →](../Day-12/README.md)

## Revision Notes

- Revision 1: Re-verified the practice questions and their intent.
- Revision 2: Re-read the theory section and tightened the wording.
- Revision 3: Fixed minor typos and improved heading consistency.
- Revision 4: Re-read the theory section and tightened the wording.
- Revision 5: Reviewed code comments for clarity.
