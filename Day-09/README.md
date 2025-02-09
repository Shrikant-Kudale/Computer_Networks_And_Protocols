# Day 09 — IPv4 Addressing, Classful vs. Classless (CIDR) & Subnetting (`ipaddress`)

**Date:** February 09, 2025 (`2025-02-09`) · **Course:** Computer Networks · **Level:** Undergraduate lab notes

[← Day-08](../Day-08/README.md) | [Repository home](../README.md) | [Day-10 →](../Day-10/README.md)

---

## 1. Concepts and Theory

### IPv4 addresses
32-bit addresses written in dotted decimal (`192.168.10.25`), split into a **network part** and a **host part**.

### Classful addressing (historic)
| Class | First octet | Default mask | Hosts/net |
|---|---|---|---|
| A | 1-126 | /8 (255.0.0.0) | 16,777,214 |
| B | 128-191 | /16 (255.255.0.0) | 65,534 |
| C | 192-223 | /24 (255.255.255.0) | 254 |
| D | 224-239 | – (multicast) | – |
| E | 240-255 | – (reserved) | – |

### CIDR and subnetting
**CIDR** (Classless Inter-Domain Routing) uses a prefix length (`/n`) instead of classes. **Subnetting** borrows host bits to create smaller networks. Private ranges: `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`.

## 2. Key Formulas

- Addresses in a /n block: `2^(32-n)`; usable hosts: `2^(32-n) - 2`
- Network address = `IP AND mask`; broadcast = network `OR` inverted mask
- Subnets created by borrowing `b` bits: `2^b`
- New prefix = `old prefix + b`

## 3. Worked Example

Split `192.168.10.0/24` into 4 subnets (borrow 2 bits → /26):

| Subnet | Range | Broadcast | Hosts |
|---|---|---|---|
| 192.168.10.0/26 | .1 – .62 | .63 | 62 |
| 192.168.10.64/26 | .65 – .126 | .127 | 62 |
| 192.168.10.128/26 | .129 – .190 | .191 | 62 |
| 192.168.10.192/26 | .193 – .254 | .255 | 62 |

## 4. Python Lab — `network_lab.py`

Run it with `python network_lab.py` (Python 3.8+; the script uses only the standard library and talks only to `127.0.0.1` unless noted in its comments).

```python
"""Day-09: Classful detection, CIDR maths and subnetting with ipaddress."""
import ipaddress


def ip_class(ip):
    """Return the historic class (A-E) of an IPv4 address."""
    first = int(str(ip).split(".")[0])
    if first < 128:
        return "A"
    if first < 192:
        return "B"
    if first < 224:
        return "C"
    return "D (multicast)" if first < 240 else "E (reserved)"


def describe(cidr):
    """Print the key facts of a network given in CIDR notation."""
    net = ipaddress.ip_network(cidr, strict=False)   # strict=False accepts host bits
    hosts = max(net.num_addresses - 2, 0)
    first = net.network_address + 1
    last = net.broadcast_address - 1
    print(f"{str(net):<18} mask={net.netmask}  wildcard={net.hostmask}")
    print(f"{'':<18} network={net.network_address}  broadcast={net.broadcast_address}")
    print(f"{'':<18} usable hosts={hosts}  range={first} - {last}")


def split(cidr, new_prefix):
    """Divide a network into equal subnets with the given prefix length."""
    net = ipaddress.ip_network(cidr)
    return list(net.subnets(new_prefix=new_prefix))


def main():
    print("=== Classful view ===")
    for ip in ("10.1.1.1", "172.20.5.9", "192.168.1.1", "224.0.0.5", "250.1.1.1"):
        print(f"{ip:<14} class {ip_class(ip)}")

    print("\n=== CIDR details ===")
    describe("10.7.133.77/20")
    describe("192.168.10.0/27")
    describe("203.0.113.8/30")

    print("\n=== Subnetting 192.168.10.0/24 into /26 blocks ===")
    for sub in split("192.168.10.0/24", 26):
        print(f"{str(sub):<18} hosts={sub.num_addresses - 2}")

    print("\n=== Membership and private ranges ===")
    net = ipaddress.ip_network("192.168.10.0/24")
    for ip in ("192.168.10.200", "192.168.11.1"):
        print(f"{ip} in {net}: {ipaddress.ip_address(ip) in net}")
    for ip in ("10.0.0.1", "172.32.0.1", "8.8.8.8"):
        print(f"{ip:<11} private={ipaddress.ip_address(ip).is_private}")


if __name__ == "__main__":
    main()
```

## 5. Practice Questions

1. Which class is `172.20.5.9`? What is its default mask?
2. How many usable hosts are in a /27? A /30?
3. Find the network and broadcast address of `10.7.133.77/20`.

---

[← Day-08](../Day-08/README.md) | [Repository home](../README.md) | [Day-10 →](../Day-10/README.md)

## Revision Notes

- Revision 1: Added a clarifying remark to the worked example.
- Revision 2: Fixed minor typos and improved heading consistency.
- Revision 3: Improved readability of the protocol description.
- Revision 4: Re-verified the practice questions and their intent.
- Revision 5: Improved readability of the protocol description.
