# Day 12 — IPv6 Addressing, Header Simplification & Dual-Stack Transition

**Date:** February 12, 2025 (`2025-02-12`) · **Course:** Computer Networks · **Level:** Undergraduate lab notes

[← Day-11](../Day-11/README.md) | [Repository home](../README.md) | [Day-13 →](../Day-13/README.md)

---

## 1. Concepts and Theory

### Why IPv6?
IPv4 has ~4.3 billion addresses and is exhausted. IPv6 uses **128-bit** addresses (`2001:db8::1`), giving about `3.4 × 10^38` addresses.

### Address notation
Eight groups of 16-bit hex. Leading zeros in a group may be dropped and **one** run of all-zero groups may be replaced by `::`.

### Address types
Unicast (global `2000::/3`, link-local `fe80::/10`, unique-local `fc00::/7`), multicast (`ff00::/8`), and anycast. There is **no broadcast**.

### Header simplification
Fixed **40-byte** header, no header checksum, no fragmentation by routers (only the source fragments), optional features moved to **extension headers**. Fields: Version, Traffic Class, Flow Label, Payload Length, Next Header, Hop Limit, Source, Destination.

### Transition mechanisms
**Dual stack** (run IPv4 and IPv6 together), **tunnelling** (IPv6 inside IPv4) and **translation** (NAT64/DNS64).

## 2. Key Formulas

- Total addresses: `2^128`
- Typical LAN prefix: `/64` (64-bit interface ID)
- EUI-64: split MAC in half, insert `FF:FE`, flip the 7th bit (`U/L`) of the first byte
- IPv6 fixed header: `"!IHBB16s16s"` = 40 bytes

## 3. Worked Example

MAC `00:1A:2B:3C:4D:5E` → EUI-64:
- Insert `FFFE` → `00:1A:2B:FF:FE:3C:4D:5E`; flip bit 7 of `00` → `02`
- Interface ID `021A:2BFF:FE3C:4D5E` → link-local `fe80::21a:2bff:fe3c:4d5e`

`2001:0db8:0000:0000:0000:0000:0000:0001` compresses to `2001:db8::1`.

## 4. Python Lab — `network_lab.py`

Run it with `python network_lab.py` (Python 3.8+; the script uses only the standard library and talks only to `127.0.0.1` unless noted in its comments).

```python
"""Day-12: IPv6 notation, address types, EUI-64 and the 40-byte header."""
import ipaddress
import socket
import struct


def eui64_link_local(mac):
    """Build a link-local IPv6 address from a MAC using EUI-64."""
    octets = [int(x, 16) for x in mac.split(":")]
    octets[0] ^= 0x02                                   # flip the U/L bit
    iid = octets[:3] + [0xFF, 0xFE] + octets[3:]       # insert FF:FE in the middle
    iid_int = int.from_bytes(bytes(iid), "big")
    return ipaddress.IPv6Address((0xFE80 << 112) | iid_int)


def address_kind(text):
    """Classify an IPv6 address."""
    ip = ipaddress.IPv6Address(text)
    if ip.is_loopback:
        return "loopback"
    if ip.is_link_local:
        return "link-local"
    if ip.is_multicast:
        return "multicast"
    if ip in ipaddress.ip_network("fc00::/7"):
        return "unique-local"
    return "global unicast" if ip in ipaddress.ip_network("2000::/3") else "other"


def build_ipv6_header(src, dst, payload_len, next_header=6, hop_limit=64):
    """Pack the fixed 40-byte IPv6 header."""
    first_word = (6 << 28) | (0 << 20) | 0              # version, traffic class, flow label
    return struct.pack("!IHBB16s16s", first_word, payload_len, next_header, hop_limit,
                       socket.inet_pton(socket.AF_INET6, src),
                       socket.inet_pton(socket.AF_INET6, dst))


def main():
    addr = ipaddress.IPv6Address("2001:0db8:0000:0000:0000:0000:0000:0001")
    print("Compressed:", addr.compressed)
    print("Exploded  :", addr.exploded)

    print("\nAddress types:")
    for text in ("::1", "fe80::1", "ff02::1", "fd12:3456::1", "2001:db8::1"):
        print(f"  {text:<14} {address_kind(text)}")

    print("\nEUI-64 link-local for 00:1A:2B:3C:4D:5E ->", eui64_link_local("00:1A:2B:3C:4D:5E"))

    hdr = build_ipv6_header("2001:db8::1", "2001:db8::2", payload_len=20)
    print(f"\nIPv6 header is {len(hdr)} bytes:", hdr.hex(" ", 4))

    print("\nDual-stack lookup for 'localhost' (families your OS offers):")
    try:
        families = {info[0].name for info in socket.getaddrinfo("localhost", 80, proto=socket.IPPROTO_TCP)}
        print(" ", sorted(families))
    except socket.gaierror as exc:
        print("  lookup failed:", exc)


if __name__ == "__main__":
    main()
```

## 5. Practice Questions

1. Compress `fe80:0000:0000:0000:0202:b3ff:fe1e:8329`.
2. Why did IPv6 remove the header checksum?
3. Explain how a dual-stack host chooses between IPv4 and IPv6 for a destination.

---

[← Day-11](../Day-11/README.md) | [Repository home](../README.md) | [Day-13 →](../Day-13/README.md)

## Revision Notes

- Revision 1: Re-read the theory section and tightened the wording.
- Revision 2: Added a clarifying remark to the worked example.
- Revision 3: Polished the summary and revision checklist.
- Revision 4: Reviewed code comments for clarity.
- Revision 5: Re-read the theory section and tightened the wording.
- Revision 6: Re-read the theory section and tightened the wording.
- Revision 7: Added a clarifying remark to the worked example.
