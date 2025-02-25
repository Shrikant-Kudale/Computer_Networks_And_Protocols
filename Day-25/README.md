# Day 25 — Network Security Basics — Firewalls, ACLs & Packet Filtering Concepts

**Date:** February 25, 2025 (`2025-02-25`) · **Course:** Computer Networks · **Level:** Undergraduate lab notes

[← Day-24](../Day-24/README.md) | [Repository home](../README.md) | [Day-26 →](../Day-26/README.md)

---

## 1. Concepts and Theory

### Security goals (CIA)
**Confidentiality**, **Integrity**, **Availability**; plus authentication and non-repudiation.

### Firewalls
A firewall enforces policy between networks of different trust levels.
- **Packet filter** (stateless) – checks each packet against rules: source/destination IP, protocol, ports.
- **Stateful firewall** – tracks connections, automatically allows replies to outbound sessions.
- **Application/proxy firewall** – understands protocols such as HTTP.
- **DMZ** – a separate segment for public servers.

### Access Control Lists (ACLs)
An ordered list of **permit/deny** rules. The first matching rule wins; an **implicit deny** ends the list. Order matters: specific rules go before general ones. Default policy options: *default deny* (safer) vs. *default allow*.

### Common threats
Port scans, spoofing, DoS/DDoS, man-in-the-middle, ARP poisoning, DNS spoofing.

## 2. Key Formulas

- Rule match: `src in src_net AND dst in dst_net AND proto matches AND dst_port matches`
- ACL evaluation: `action = first_matching_rule.action else deny`
- Wildcard mask = inverse of the subnet mask (`255.255.255.0` → `0.0.0.255`)

## 3. Worked Example

```
1 permit tcp any -> 10.0.0.10 port 80
2 permit tcp any -> 10.0.0.10 port 443
3 deny   ip  198.51.100.0/24 -> any
4 permit ip  192.168.1.0/24  -> any
(implicit) deny ip any any
```
A packet from `198.51.100.7` to `10.0.0.10:80` is **permitted** by rule 1 before rule 3 can block it - a classic ordering mistake.

## 4. Python Lab — `network_lab.py`

Run it with `python network_lab.py` (Python 3.8+; the script uses only the standard library and talks only to `127.0.0.1` unless noted in its comments).

```python
"""Day-25: Ordered ACL packet filter with implicit deny and simple stateful replies."""
import ipaddress


class Rule:
    """One ACL line: action, protocol, source network, destination network, port."""

    def __init__(self, action, proto, src, dst, port=None):
        self.action, self.proto, self.port = action, proto, port
        self.src, self.dst = ipaddress.ip_network(src), ipaddress.ip_network(dst)

    def matches(self, pkt):
        """True when every field of the packet fits this rule."""
        return (self.proto in ("ip", pkt["proto"])
                and ipaddress.ip_address(pkt["src"]) in self.src
                and ipaddress.ip_address(pkt["dst"]) in self.dst
                and self.port in (None, pkt.get("dport")))


class Firewall:
    """First-match ACL plus a connection table for return traffic."""

    def __init__(self, rules):
        self.rules = rules
        self.state = set()                   # established (src, sport, dst, dport)

    def check(self, pkt):
        key = (pkt["dst"], pkt.get("dport"), pkt["src"], pkt.get("sport"))
        if key in self.state:                # reply to something we allowed earlier
            return "permit (established)"
        for number, rule in enumerate(self.rules, start=1):
            if rule.matches(pkt):
                if rule.action == "permit":
                    self.state.add((pkt["src"], pkt.get("sport"), pkt["dst"], pkt.get("dport")))
                return f"{rule.action} (rule {number})"
        return "deny (implicit)"


def main():
    acl = [
        Rule("deny", "ip", "198.51.100.0/24", "10.0.0.0/24"),        # block a bad network first
        Rule("permit", "tcp", "0.0.0.0/0", "10.0.0.10/32", 80),
        Rule("permit", "tcp", "0.0.0.0/0", "10.0.0.10/32", 443),
        Rule("permit", "ip", "192.168.1.0/24", "0.0.0.0/0"),
    ]
    fw = Firewall(acl)
    packets = [
        {"src": "203.0.113.9", "dst": "10.0.0.10", "proto": "tcp", "sport": 40000, "dport": 80},
        {"src": "198.51.100.7", "dst": "10.0.0.10", "proto": "tcp", "sport": 40001, "dport": 80},
        {"src": "203.0.113.9", "dst": "10.0.0.10", "proto": "tcp", "sport": 40002, "dport": 22},
        {"src": "192.168.1.5", "dst": "8.8.8.8", "proto": "udp", "sport": 53000, "dport": 53},
        {"src": "8.8.8.8", "dst": "192.168.1.5", "proto": "udp", "sport": 53, "dport": 53000},
        {"src": "8.8.4.4", "dst": "192.168.1.5", "proto": "udp", "sport": 53, "dport": 53000},
    ]
    print(f"{'Source':<15}{'Destination':<14}{'Proto':<6}{'DPort':<7}Decision")
    for pkt in packets:
        print(f"{pkt['src']:<15}{pkt['dst']:<14}{pkt['proto']:<6}{pkt['dport']:<7}{fw.check(pkt)}")


if __name__ == "__main__":
    main()
```

## 5. Practice Questions

1. Why is "default deny" considered safer?
2. How does a stateful firewall let reply traffic back in without an explicit rule?
3. Reorder the ACL in the example so 198.51.100.0/24 is really blocked from the web server.

---

[← Day-24](../Day-24/README.md) | [Repository home](../README.md) | [Day-26 →](../Day-26/README.md)

## Revision Notes

- Revision 1: Improved readability of the protocol description.
- Revision 2: Polished the summary and revision checklist.
- Revision 3: Improved readability of the protocol description.
- Revision 4: Reviewed code comments for clarity.
- Revision 5: Improved readability of the protocol description.
- Revision 6: Polished the summary and revision checklist.
- Revision 7: Polished the summary and revision checklist.
