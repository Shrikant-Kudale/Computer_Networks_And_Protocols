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
