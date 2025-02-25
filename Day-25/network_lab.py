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
