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
