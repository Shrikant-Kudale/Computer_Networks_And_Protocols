"""Day-10: VLSM allocation and route summarisation (supernetting)."""
import ipaddress
import math


def prefix_for_hosts(hosts):
    """Smallest prefix length whose usable address count covers `hosts`."""
    host_bits = math.ceil(math.log2(hosts + 2))
    return 32 - host_bits


def vlsm(base_cidr, requirements):
    """Allocate one subnet per requirement, biggest requirement first."""
    base = ipaddress.ip_network(base_cidr)
    next_addr = int(base.network_address)
    plan = []
    for name, hosts in sorted(requirements.items(), key=lambda kv: -kv[1]):
        prefix = prefix_for_hosts(hosts)
        subnet = ipaddress.ip_network((next_addr, prefix))
        if not subnet.subnet_of(base):
            raise ValueError(f"{base} is too small for {name}")
        plan.append((name, hosts, subnet))
        next_addr = int(subnet.broadcast_address) + 1   # continue after this block
    return plan


def summarise(networks):
    """Collapse contiguous networks into the fewest possible prefixes."""
    nets = [ipaddress.ip_network(n) for n in networks]
    return list(ipaddress.collapse_addresses(nets))


def main():
    needs = {"Engineering": 100, "Sales": 50, "HR": 25, "Servers": 10}
    print("=== VLSM plan for 192.168.1.0/24 ===")
    print(f"{'Dept':<12}{'Need':>5}  {'Subnet':<18}{'Usable':>7}  Range")
    for name, hosts, net in vlsm("192.168.1.0/24", needs):
        first, last = net.network_address + 1, net.broadcast_address - 1
        print(f"{name:<12}{hosts:>5}  {str(net):<18}{net.num_addresses - 2:>7}  {first} - {last}")

    used = sum(n.num_addresses for _, _, n in vlsm("192.168.1.0/24", needs))
    print(f"\nAddresses used: {used} of 256")

    print("\n=== Supernetting ===")
    four = ["192.168.0.0/24", "192.168.1.0/24", "192.168.2.0/24", "192.168.3.0/24"]
    print("Four /24s ->", [str(n) for n in summarise(four)])
    gap = ["192.168.0.0/24", "192.168.2.0/24"]
    print("Non-adjacent pair ->", [str(n) for n in summarise(gap)])
    rng = ipaddress.summarize_address_range(
        ipaddress.ip_address("10.0.0.0"), ipaddress.ip_address("10.0.1.255"))
    print("10.0.0.0 - 10.0.1.255 ->", [str(n) for n in rng])


if __name__ == "__main__":
    main()
