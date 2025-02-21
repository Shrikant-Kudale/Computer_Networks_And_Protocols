# Day 21 — Domain Name System (DNS) Hierarchy, Record Types & Resolution (`socket.gethostbyname_ex`)

**Date:** February 21, 2025 (`2025-02-21`) · **Course:** Computer Networks · **Level:** Undergraduate lab notes

[← Day-20](../Day-20/README.md) | [Repository home](../README.md) | [Day-22 →](../Day-22/README.md)

---

## 1. Concepts and Theory

### What DNS does
Translates human-friendly names (`www.example.com`) to IP addresses (and more). It is a **distributed, hierarchical database** that mainly uses UDP port 53 (TCP for large replies and zone transfers).

### Hierarchy
**Root** (`.`) → **TLD** servers (`.com`, `.org`, `.in`) → **authoritative** servers for the domain (`example.com`).

### Resolution
- **Recursive**: the client's *resolver* does all the work and returns the final answer.
- **Iterative**: each server answers with the *next server to ask* (root → TLD → authoritative).
- Answers are **cached** according to their **TTL**.

### Common record types
| Type | Meaning |
|---|---|
| A / AAAA | Name → IPv4 / IPv6 address |
| CNAME | Alias to another name |
| MX | Mail exchanger for the domain |
| NS | Authoritative name servers |
| TXT | Free text (SPF, verification) |
| PTR | Reverse lookup, IP → name |

## 2. Key Formulas

- DNS header = 12 bytes: `"!HHHHHH"` (id, flags, qdcount, ancount, nscount, arcount)
- QNAME encoding: each label is `length byte + characters`, ended by `0x00`
- Cache lifetime = `TTL` seconds

## 3. Worked Example

Resolving `www.example.com` iteratively:
1. Resolver asks a **root** server → "ask the `.com` TLD servers".
2. Resolver asks the **`.com` TLD** → "ask `ns1.example.com`".
3. Resolver asks the **authoritative** server → `A 93.184.216.34`.

Encoded name for `example.com`: `07 65 78 61 6d 70 6c 65 03 63 6f 6d 00`.

## 4. Python Lab — `network_lab.py`

Run it with `python network_lab.py` (Python 3.8+; the script uses only the standard library and talks only to `127.0.0.1` unless noted in its comments).

```python
"""Day-21: DNS hierarchy simulation, query packet encoding and real lookups."""
import socket
import struct

# A toy hierarchy: root -> TLD -> authoritative server records
ROOT = {"com": "tld-com-server"}
TLD = {"tld-com-server": {"example.com": "ns1.example.com"}}
AUTH = {"ns1.example.com": {"www.example.com": {"A": "93.184.216.34"},
                            "example.com": {"MX": "mail.example.com", "NS": "ns1.example.com"}}}


def iterative_resolve(name, rtype="A"):
    """Walk root -> TLD -> authoritative, printing every referral."""
    tld = name.rsplit(".", 1)[-1]
    tld_server = ROOT[tld]
    print(f"  root says: ask {tld_server}")
    domain = ".".join(name.split(".")[-2:])
    auth_server = TLD[tld_server][domain]
    print(f"  {tld_server} says: ask {auth_server}")
    answer = AUTH[auth_server][name][rtype]
    print(f"  {auth_server} answers: {name} {rtype} {answer}")
    return answer


def encode_name(name):
    """example.com -> b'\\x07example\\x03com\\x00'."""
    parts = name.split(".")
    return b"".join(bytes([len(p)]) + p.encode() for p in parts) + b"\x00"


def build_query(name, qtype=1, ident=0x1234):
    """Build a standard DNS query (recursion desired) for an A record."""
    header = struct.pack("!HHHHHH", ident, 0x0100, 1, 0, 0, 0)
    return header + encode_name(name) + struct.pack("!HH", qtype, 1)


def main():
    print("=== Iterative resolution of www.example.com ===")
    iterative_resolve("www.example.com")
    print("\n=== Other records ===")
    iterative_resolve("example.com", "MX")

    query = build_query("example.com")
    print(f"\nDNS query is {len(query)} bytes:\n  {query.hex(' ')}")

    print("\n=== Real resolver lookups ===")
    for host in ("localhost", "example.com"):
        try:
            canonical, aliases, addresses = socket.gethostbyname_ex(host)
            print(f"  {host}: canonical={canonical} aliases={aliases} addresses={addresses}")
        except socket.gaierror as exc:
            print(f"  {host}: lookup failed ({exc}) - are you offline?")

    try:
        print("  reverse of 127.0.0.1 ->", socket.gethostbyaddr("127.0.0.1")[0])
    except (socket.herror, socket.gaierror) as exc:
        print("  reverse lookup failed:", exc)


if __name__ == "__main__":
    main()
```

## 5. Practice Questions

1. Why is DNS usually UDP, and when does it fall back to TCP?
2. What is the difference between recursive and iterative queries?
3. Why does caching with a TTL make DNS scale?

---

[← Day-20](../Day-20/README.md) | [Repository home](../README.md) | [Day-22 →](../Day-22/README.md)

## Revision Notes

- Revision 1: Fixed minor typos and improved heading consistency.
- Revision 2: Reviewed code comments for clarity.
- Revision 3: Added a clarifying remark to the worked example.
- Revision 4: Fixed minor typos and improved heading consistency.
- Revision 5: Cross-checked formulas against the lecture slides.
- Revision 6: Improved readability of the protocol description.
- Revision 7: Improved readability of the protocol description.
