# Day 01 — Network Topologies, LAN/MAN/WAN & Packet vs. Circuit Switching

**Date:** February 01, 2025 (`2025-02-01`) · **Course:** Computer Networks · **Level:** Undergraduate lab notes

[Repository home](../README.md) | [Day-02 →](../Day-02/README.md)

---

## 1. Concepts and Theory

### Network topologies
A **topology** is the physical or logical arrangement of nodes and links.

| Topology | Idea | Strength | Weakness |
|---|---|---|---|
| Bus | All nodes share one backbone cable | Cheap, little cabling | One cable fault stops everyone |
| Star | Every node connects to a central switch/hub | Easy to manage, faults are isolated | Central device is a single point of failure |
| Ring | Each node links to two neighbours | Predictable access | One break can disrupt the ring |
| Mesh | Every node links to every other node | Very reliable | Expensive: many links and ports |

### LAN, MAN and WAN
- **LAN** – a building or campus (Ethernet, Wi-Fi), typically up to a few km.
- **MAN** – a city-wide network (cable TV network, metro fibre), tens of km.
- **WAN** – countries or continents (the Internet backbone, leased lines).

### Circuit vs. packet switching
- **Circuit switching** reserves a dedicated path before data flows (classic telephone network). Setup delay, but constant rate and no reordering. Idle capacity is wasted.
- **Packet switching** splits data into packets that are forwarded hop by hop using *store-and-forward*. No setup, statistical sharing of links, but queuing delay and possible loss. The Internet uses it.

## 2. Key Formulas

- Links in a full mesh of `n` nodes: `n(n-1)/2`; ports per node: `n-1`
- Bus / star: `n-1` links; ring: `n` links
- Circuit-switched time: `T = setup + L/R + propagation`
- Packet-switched time (store-and-forward, `k` hops, `N` packets of size `p`):
  `T = (N + k - 1) * (p/R) + k * Tprop`
  where `L` = message size (bits), `R` = link rate (bits/s), `N = ceil(L/p)`

## 3. Worked Example

Send **1 Mbit** over **3 hops**, each at **1 Mbps**, packet size **10 kbit**, propagation 1 ms per hop (ignore header overhead):

- `N = 1,000,000 / 10,000 = 100` packets, `p/R = 10 ms`
- `T = (100 + 3 - 1) * 10 ms + 3 * 1 ms = 1020 ms + 3 ms = 1023 ms`
- Sending the whole message as ONE packet would need `3 * 1000 ms = 3000 ms` – pipelining packets is far faster.

A full mesh of 8 nodes needs `8*7/2 = 28` links.

## 4. Python Lab — `network_lab.py`

Run it with `python network_lab.py` (Python 3.8+; the script uses only the standard library and talks only to `127.0.0.1` unless noted in its comments).

```python
"""Day-01: Network topologies, LAN/MAN/WAN and packet vs. circuit switching."""
import math


def topology_links(n):
    """Number of links needed to connect n nodes in each topology."""
    return {
        "bus": n - 1,              # n drop lines share one backbone
        "star": n - 1,             # every node connects to the central device
        "ring": n,                 # each node links to its next neighbour
        "mesh": n * (n - 1) // 2,  # every pair of nodes gets its own link
    }


def circuit_time(msg_bits, rate_bps, setup_s, prop_s):
    """Circuit switching: pay the setup once, then stream at the full rate."""
    return setup_s + msg_bits / rate_bps + prop_s


def packet_time(msg_bits, pkt_bits, rate_bps, hops, prop_per_hop_s):
    """Packet switching with store-and-forward at every hop."""
    n_pkts = math.ceil(msg_bits / pkt_bits)
    t_pkt = pkt_bits / rate_bps          # time to push one packet onto a link
    return (n_pkts + hops - 1) * t_pkt + hops * prop_per_hop_s


def classify_network(span_km):
    """Very rough LAN / MAN / WAN classification by geographic span."""
    if span_km <= 10:
        return "LAN"
    if span_km <= 100:
        return "MAN"
    return "WAN"


def main():
    print("=== Links required per topology ===")
    for n in (4, 8, 16):
        print(f"{n:>2} nodes -> {topology_links(n)}")

    print("\n=== Switching comparison: 1 Mbit over 3 hops at 1 Mbps ===")
    c_time = circuit_time(1_000_000, 1_000_000, setup_s=0.5, prop_s=0.003)
    p_time = packet_time(1_000_000, 10_000, 1_000_000, hops=3, prop_per_hop_s=0.001)
    one_pkt = packet_time(1_000_000, 1_000_000, 1_000_000, hops=3, prop_per_hop_s=0.001)
    print(f"Circuit switching (0.5 s setup) : {c_time:.3f} s")
    print(f"Packet switching (10 kbit pkts) : {p_time:.3f} s")
    print(f"Single giant packet (no split)  : {one_pkt:.3f} s")

    print("\n=== Network scope ===")
    for span in (0.2, 40, 3000):
        print(f"{span:>7} km -> {classify_network(span)}")


if __name__ == "__main__":
    main()
```

## 5. Practice Questions

1. How many links does a 20-node full mesh need? How many ports does each node need?
2. Why does splitting a message into packets reduce end-to-end delay on a multi-hop path?
3. Give one application that prefers circuit switching and one that prefers packet switching, with reasons.

---

[Repository home](../README.md) | [Day-02 →](../Day-02/README.md)

## Revision Notes

- Revision 1: Added a clarifying remark to the worked example.
- Revision 2: Cross-checked formulas against the lecture slides.
