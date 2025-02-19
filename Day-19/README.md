# Day 19 — Network Address Translation (NAT), PAT & Port Forwarding

**Date:** February 19, 2025 (`2025-02-19`) · **Course:** Computer Networks · **Level:** Undergraduate lab notes

[← Day-18](../Day-18/README.md) | [Repository home](../README.md) | [Day-20 →](../Day-20/README.md)

---

## 1. Concepts and Theory

### Why NAT?
IPv4 addresses are scarce. Hosts inside a LAN use **private addresses** (RFC 1918: `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`). A NAT router rewrites packet addresses so many private hosts share one (or a few) **public** IPs.

### Types
- **Static NAT** – one private IP ↔ one public IP (1:1).
- **Dynamic NAT** – private IPs map to a pool of public IPs.
- **PAT / NAT overload** – many private IPs share **one** public IP, distinguished by **port numbers**. This is what home routers do.

### How PAT works
Outbound packet `(192.168.1.10:51000)` → router rewrites to `(203.0.113.5:40001)` and records the mapping in the **NAT table**. The reply to `203.0.113.5:40001` is looked up and translated back.

### Port forwarding
A static inbound rule such as *public port 8080 → 192.168.1.50:80* lets Internet clients reach a server behind NAT. Without a rule, unsolicited inbound packets are dropped.

## 2. Key Formulas

- Max simultaneous PAT sessions per public IP ≈ `65,535 - 1,024` usable ports (≈ 64,000)
- Mapping: `(private IP, private port) ↔ (public IP, public port)`
- Port forward rule: `(public port) → (private IP, private port)`

## 3. Worked Example

| Direction | Source | Destination |
|---|---|---|
| Inside | 192.168.1.10:51000 | 93.184.216.34:80 |
| After NAT | 203.0.113.5:40001 | 93.184.216.34:80 |
| Reply | 93.184.216.34:80 | 203.0.113.5:40001 |
| After reverse NAT | 93.184.216.34:80 | 192.168.1.10:51000 |

## 4. Python Lab — `network_lab.py`

Run it with `python network_lab.py` (Python 3.8+; the script uses only the standard library and talks only to `127.0.0.1` unless noted in its comments).

```python
"""Day-19: A tiny PAT (NAT overload) router with port forwarding."""
import ipaddress

PRIVATE_RANGES = [ipaddress.ip_network(n) for n in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")]


def is_rfc1918(ip):
    """True when the address belongs to a private (RFC 1918) range."""
    return any(ipaddress.ip_address(ip) in net for net in PRIVATE_RANGES)


class PatRouter:
    """Translate (private ip, port) pairs to one public IP with unique ports."""

    def __init__(self, public_ip, first_port=40000):
        self.public_ip = public_ip
        self.next_port = first_port
        self.out_map = {}            # (priv_ip, priv_port) -> public_port
        self.in_map = {}             # public_port -> (priv_ip, priv_port)
        self.forwards = {}           # public_port -> (priv_ip, priv_port), static rules

    def outbound(self, priv_ip, priv_port, dst):
        """Rewrite the source of an outgoing packet and remember the mapping."""
        key = (priv_ip, priv_port)
        if key not in self.out_map:
            self.out_map[key] = self.next_port
            self.in_map[self.next_port] = key
            self.next_port += 1
        return (self.public_ip, self.out_map[key]), dst

    def inbound(self, public_port):
        """Find the inside host for a packet arriving at the public IP."""
        if public_port in self.forwards:
            return self.forwards[public_port], "port-forward"
        if public_port in self.in_map:
            return self.in_map[public_port], "nat-table"
        return None, "dropped (no mapping)"

    def add_forward(self, public_port, priv_ip, priv_port):
        """Create a static inbound rule (port forwarding)."""
        self.forwards[public_port] = (priv_ip, priv_port)


def main():
    print("=== Private address check ===")
    for ip in ("192.168.1.10", "172.31.255.1", "172.32.0.1", "8.8.8.8"):
        print(f"  {ip:<13} private={is_rfc1918(ip)}")

    router = PatRouter("203.0.113.5")
    web = ("93.184.216.34", 80)
    print("\n=== Outbound translations ===")
    for host, port in (("192.168.1.10", 51000), ("192.168.1.11", 51000), ("192.168.1.10", 51001)):
        src, dst = router.outbound(host, port, web)
        print(f"  {host}:{port} -> {src[0]}:{src[1]} to {dst[0]}:{dst[1]}")

    router.add_forward(8080, "192.168.1.50", 80)
    print("\n=== Inbound lookups ===")
    for port in (40001, 8080, 12345):
        target, how = router.inbound(port)
        print(f"  public port {port:>5} -> {target}  [{how}]")


if __name__ == "__main__":
    main()
```

## 5. Practice Questions

1. Why does NAT break true end-to-end connectivity?
2. How does PAT tell two hosts apart when both use source port 50000?
3. Write a port-forwarding rule to expose a web server at 192.168.1.50 on public port 8080.

---

[← Day-18](../Day-18/README.md) | [Repository home](../README.md) | [Day-20 →](../Day-20/README.md)

## Revision Notes

- Revision 1: Reviewed code comments for clarity.
- Revision 2: Re-verified the practice questions and their intent.
- Revision 3: Polished the summary and revision checklist.
- Revision 4: Re-read the theory section and tightened the wording.
- Revision 5: Polished the summary and revision checklist.
- Revision 6: Re-verified the practice questions and their intent.
- Revision 7: Re-verified the practice questions and their intent.
