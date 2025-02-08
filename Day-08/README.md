# Day 08 — Network Layer — IPv4 Header Structure & Packet Fragmentation (`struct`)

**Date:** February 08, 2025 (`2025-02-08`) · **Course:** Computer Networks · **Level:** Undergraduate lab notes

[← Day-07](../Day-07/README.md) | [Repository home](../README.md) | [Day-09 →](../Day-09/README.md)

---

## 1. Concepts and Theory

### Network layer job
Logical addressing, forwarding and routing of **packets** from source host to destination host across many networks. IPv4 is connectionless and *best effort*.

### IPv4 header (20 bytes minimum)
| Field | Bits | Purpose |
|---|---|---|
| Version | 4 | Always 4 |
| IHL | 4 | Header length in 32-bit words (min 5) |
| DSCP/ECN | 8 | Service class / congestion bits |
| Total Length | 16 | Header + data in bytes (max 65,535) |
| Identification | 16 | Groups fragments of one datagram |
| Flags | 3 | Reserved, DF (don't fragment), MF (more fragments) |
| Fragment Offset | 13 | Position of fragment in 8-byte units |
| TTL | 8 | Hop limit, decremented at each router |
| Protocol | 8 | 6 = TCP, 17 = UDP, 1 = ICMP |
| Header Checksum | 16 | Covers the header only |
| Source / Destination | 32 + 32 | IPv4 addresses |

### Fragmentation
If a datagram is bigger than a link's **MTU**, the router splits it. Every fragment (except possibly the last) carries data in a multiple of 8 bytes. Only the **destination host** reassembles fragments.

## 2. Key Formulas

- Header length = `IHL * 4` bytes
- Max data per fragment = `floor((MTU - header) / 8) * 8`
- Fragment offset field = `byte_offset / 8`
- Number of fragments = `ceil(payload / max_data_per_fragment)`
- `struct` format for the fixed header: `"!BBHHHBBH4s4s"` (20 bytes)

## 3. Worked Example

A 4000-byte datagram (20 B header + 3980 B data) crosses a link with **MTU = 1500**:

- Max data per fragment = `floor(1480 / 8) * 8 = 1480`
- Fragment 1: 1480 B, offset 0, MF=1
- Fragment 2: 1480 B, offset 185, MF=1
- Fragment 3: 1020 B, offset 370, MF=0

## 4. Python Lab — `network_lab.py`

Run it with `python network_lab.py` (Python 3.8+; the script uses only the standard library and talks only to `127.0.0.1` unless noted in its comments).

```python
"""Day-08: Build/parse an IPv4 header with struct and fragment a datagram."""
import socket
import struct

HEADER_FMT = "!BBHHHBBH4s4s"      # 20-byte IPv4 header, network byte order


def checksum(data):
    """16-bit one's-complement checksum of the header."""
    total = sum((data[i] << 8) | data[i + 1] for i in range(0, len(data), 2))
    while total >> 16:
        total = (total & 0xFFFF) + (total >> 16)
    return ~total & 0xFFFF


def build_header(src, dst, payload_len, ident, flags=0, offset=0, ttl=64, proto=6):
    """Pack an IPv4 header and fill in the checksum."""
    ver_ihl = (4 << 4) | 5
    flags_offset = (flags << 13) | offset
    fields = (ver_ihl, 0, 20 + payload_len, ident, flags_offset, ttl, proto, 0,
              socket.inet_aton(src), socket.inet_aton(dst))
    raw = struct.pack(HEADER_FMT, *fields)
    chk = checksum(raw)
    return raw[:10] + struct.pack("!H", chk) + raw[12:]


def parse_header(raw):
    """Unpack the fixed 20-byte header into a readable dictionary."""
    v_ihl, _, tot, ident, fo, ttl, proto, chk, src, dst = struct.unpack(HEADER_FMT, raw[:20])
    return {"version": v_ihl >> 4, "ihl": v_ihl & 0xF, "total_len": tot, "id": ident,
            "DF": (fo >> 14) & 1, "MF": (fo >> 13) & 1, "offset": fo & 0x1FFF,
            "ttl": ttl, "proto": proto, "checksum": hex(chk),
            "src": socket.inet_ntoa(src), "dst": socket.inet_ntoa(dst)}


def fragment(payload_len, mtu, header_len=20):
    """Return (offset_field, data_len, more_fragments) for every fragment."""
    max_data = (mtu - header_len) // 8 * 8      # must be a multiple of 8
    frags, sent = [], 0
    while sent < payload_len:
        size = min(max_data, payload_len - sent)
        more = 1 if sent + size < payload_len else 0
        frags.append((sent // 8, size, more))
        sent += size
    return frags


def main():
    hdr = build_header("192.168.1.10", "10.0.0.5", payload_len=3980, ident=0x1234)
    print("Header bytes:", hdr.hex(" "))
    for key, value in parse_header(hdr).items():
        print(f"  {key:<10} {value}")
    print("Checksum verifies:", checksum(hdr) == 0)

    print("\nFragmenting 3980 bytes of data over MTU 1500:")
    for off, size, mf in fragment(3980, 1500):
        print(f"  offset={off:<4} data={size:<5} MF={mf}")


if __name__ == "__main__":
    main()
```

## 5. Practice Questions

1. Why must fragment data lengths (except the last) be multiples of 8?
2. What happens if a packet with DF=1 is larger than the MTU?
3. Fragment a 2500-byte datagram (20 B header) for MTU 1000.

---

[← Day-07](../Day-07/README.md) | [Repository home](../README.md) | [Day-09 →](../Day-09/README.md)

## Revision Notes

- Revision 1: Added a clarifying remark to the worked example.
- Revision 2: Reviewed code comments for clarity.
- Revision 3: Re-read the theory section and tightened the wording.
- Revision 4: Re-read the theory section and tightened the wording.
- Revision 5: Polished the summary and revision checklist.
- Revision 6: Fixed minor typos and improved heading consistency.
- Revision 7: Improved readability of the protocol description.
