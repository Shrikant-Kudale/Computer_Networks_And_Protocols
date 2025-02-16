# Day 16 — TCP Segment Structure, 3-Way Handshake & Connection Teardown

**Date:** February 16, 2025 (`2025-02-16`) · **Course:** Computer Networks · **Level:** Undergraduate lab notes

[← Day-15](../Day-15/README.md) | [Repository home](../README.md) | [Day-17 →](../Day-17/README.md)

---

## 1. Concepts and Theory

### TCP features
Connection-oriented, reliable, ordered byte stream with flow and congestion control.

### Segment header (20 bytes minimum)
Source port (16), destination port (16), **sequence number** (32), **acknowledgement number** (32), data offset (4), flags (`URG ACK PSH RST SYN FIN`), window (16), checksum (16), urgent pointer (16).

### Three-way handshake
1. **SYN** – client sends `seq = x`.
2. **SYN-ACK** – server sends `seq = y`, `ack = x + 1`.
3. **ACK** – client sends `seq = x + 1`, `ack = y + 1`.
SYN and FIN each consume one sequence number.

### Teardown
Four steps: `FIN → ACK → FIN → ACK`. The side that closes first enters **TIME_WAIT** for 2×MSL so late segments die out. `RST` aborts a connection immediately.

### Main states
CLOSED → LISTEN / SYN_SENT → SYN_RCVD → ESTABLISHED → FIN_WAIT_1/2 → TIME_WAIT → CLOSED.

## 2. Key Formulas

- Header length = `data_offset * 4` bytes (min 20)
- ACK number = next byte the receiver expects = `seq + data length` (+1 for SYN/FIN)
- TCP header: `"!HHIIBBHHH"` = 20 bytes
- Flag bits: FIN=0x01, SYN=0x02, RST=0x04, PSH=0x08, ACK=0x10, URG=0x20

## 3. Worked Example

Client ISN = 1000, server ISN = 5000:

| Step | Flags | Seq | Ack |
|---|---|---|---|
| 1 | SYN | 1000 | 0 |
| 2 | SYN,ACK | 5000 | 1001 |
| 3 | ACK | 1001 | 5001 |

Client then sends 100 bytes: `seq=1001`; server answers `ack=1101`.

## 4. Python Lab — `network_lab.py`

Run it with `python network_lab.py` (Python 3.8+; the script uses only the standard library and talks only to `127.0.0.1` unless noted in its comments).

```python
"""Day-16: TCP header packing, handshake sequence numbers and a real local connect."""
import socket
import struct
import threading

FLAGS = {"FIN": 0x01, "SYN": 0x02, "RST": 0x04, "PSH": 0x08, "ACK": 0x10, "URG": 0x20}


def tcp_segment(sport, dport, seq, ack, flags, window=65535):
    """Pack a 20-byte TCP header (checksum left as 0 for this demo)."""
    flag_bits = sum(FLAGS[f] for f in flags)
    offset_byte = 5 << 4                    # header = 5 * 4 = 20 bytes
    return struct.pack("!HHIIBBHHH", sport, dport, seq, ack, offset_byte,
                       flag_bits, window, 0, 0)


def describe(raw):
    """Decode a packed TCP header back to readable fields."""
    sport, dport, seq, ack, off, fl, win, _, _ = struct.unpack("!HHIIBBHHH", raw)
    names = [n for n, bit in FLAGS.items() if fl & bit]
    return f"{sport}->{dport} seq={seq} ack={ack} flags={','.join(names)} win={win}"


def three_way_handshake(client_isn, server_isn):
    """Return the three handshake segments with correct seq/ack numbers."""
    return [("client", tcp_segment(50000, 80, client_isn, 0, ["SYN"])),
            ("server", tcp_segment(80, 50000, server_isn, client_isn + 1, ["SYN", "ACK"])),
            ("client", tcp_segment(50000, 80, client_isn + 1, server_isn + 1, ["ACK"]))]


def teardown(c_seq, s_seq):
    """Four-step connection close initiated by the client."""
    return [("client", tcp_segment(50000, 80, c_seq, s_seq, ["FIN", "ACK"])),
            ("server", tcp_segment(80, 50000, s_seq, c_seq + 1, ["ACK"])),
            ("server", tcp_segment(80, 50000, s_seq, c_seq + 1, ["FIN", "ACK"])),
            ("client", tcp_segment(50000, 80, c_seq + 1, s_seq + 1, ["ACK"]))]


def accept_once(srv, box):
    """Accept one connection; the OS performs the real 3-way handshake."""
    conn, addr = srv.accept()
    box["peer"] = addr
    conn.close()


def main():
    print("=== Simulated 3-way handshake ===")
    for who, seg in three_way_handshake(1000, 5000):
        print(f"  {who:<6} {describe(seg)}")
    print("\n=== Simulated teardown ===")
    for who, seg in teardown(1101, 5001):
        print(f"  {who:<6} {describe(seg)}")

    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.bind(("127.0.0.1", 0))
    srv.listen(1)                                   # state: LISTEN
    box = {}
    thread = threading.Thread(target=accept_once, args=(srv, box))
    thread.start()
    cli = socket.create_connection(srv.getsockname(), timeout=3)   # SYN, SYN-ACK, ACK
    print("\n=== Real loopback connection ===")
    print("  client socket:", cli.getsockname(), "->", cli.getpeername())
    thread.join()
    print("  server saw peer:", box["peer"])
    cli.close()
    srv.close()


if __name__ == "__main__":
    main()
```

## 5. Practice Questions

1. Why does a SYN consume one sequence number even though it carries no data?
2. Why is a two-way handshake not enough?
3. What is the purpose of TIME_WAIT?

---

[← Day-15](../Day-15/README.md) | [Repository home](../README.md) | [Day-17 →](../Day-17/README.md)

## Revision Notes

- Revision 1: Improved readability of the protocol description.
- Revision 2: Re-read the theory section and tightened the wording.
- Revision 3: Re-read the theory section and tightened the wording.
- Revision 4: Polished the summary and revision checklist.
- Revision 5: Reviewed code comments for clarity.
