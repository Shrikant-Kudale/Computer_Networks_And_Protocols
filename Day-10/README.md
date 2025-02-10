# Day 10 — Variable Length Subnet Masking (VLSM) & Supernetting Worked Examples

**Date:** February 10, 2025 (`2025-02-10`) · **Course:** Computer Networks · **Level:** Undergraduate lab notes

[← Day-09](../Day-09/README.md) | [Repository home](../README.md) | [Day-11 →](../Day-11/README.md)

---

## 1. Concepts and Theory

### Why VLSM?
Fixed-size subnets waste addresses when departments need different numbers of hosts. **VLSM** assigns each subnet a prefix that fits its requirement.

### VLSM procedure
1. List subnets from **largest to smallest** host requirement.
2. For each, find the smallest block with `2^h - 2 >= hosts` (host bits `h`).
3. Allocate blocks one after another starting from the base address, keeping each block aligned to its own size.

### Supernetting (route aggregation)
Several contiguous blocks are merged into one shorter prefix to shrink routing tables. Rules: blocks must be **contiguous**, have a **power-of-two** count, and the first block must be aligned on the summary boundary.

## 2. Key Formulas

- Host bits needed: `h = ceil(log2(hosts + 2))`; prefix = `32 - h`
- Block size = `2^h` addresses
- Summary of `2^k` contiguous blocks of prefix `/p` → prefix `/(p - k)`

## 3. Worked Example

Base `192.168.1.0/24`, requirements 100, 50, 25, 10 hosts:

| Need | Block | Network | Usable range |
|---|---|---|---|
| 100 | /25 (126) | 192.168.1.0/25 | .1 – .126 |
| 50 | /26 (62) | 192.168.1.128/26 | .129 – .190 |
| 25 | /27 (30) | 192.168.1.192/27 | .193 – .222 |
| 10 | /28 (14) | 192.168.1.224/28 | .225 – .238 |

Supernet: `192.168.0.0/24` … `192.168.3.0/24` → `192.168.0.0/22`.

## 4. Python Lab — `network_lab.py`

Run it with `python network_lab.py` (Python 3.8+; the script uses only the standard library and talks only to `127.0.0.1` unless noted in its comments).

```python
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
```

## 5. Practice Questions

1. Allocate subnets for 60, 30, 12 and 2 hosts from `10.0.0.0/24` using VLSM.
2. Can `192.168.1.0/24` and `192.168.2.0/24` be summarised as `192.168.0.0/23`? Why or why not?
3. Which prefix would you use for a point-to-point router link?

---

[← Day-09](../Day-09/README.md) | [Repository home](../README.md) | [Day-11 →](../Day-11/README.md)

## Revision Notes

- Revision 1: Re-verified the practice questions and their intent.
- Revision 2: Reviewed code comments for clarity.
- Revision 3: Fixed minor typos and improved heading consistency.
- Revision 4: Polished the summary and revision checklist.
- Revision 5: Re-verified the practice questions and their intent.
- Revision 6: Re-read the theory section and tightened the wording.
- Revision 7: Re-verified the practice questions and their intent.
