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
