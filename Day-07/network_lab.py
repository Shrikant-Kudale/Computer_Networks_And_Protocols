"""Day-07: ALOHA throughput, CSMA/CD minimum frame size and exponential backoff."""
import math
import random


def pure_aloha(g):
    """Throughput of pure ALOHA at offered load G."""
    return g * math.exp(-2 * g)


def slotted_aloha(g):
    """Throughput of slotted ALOHA at offered load G."""
    return g * math.exp(-g)


def min_frame_bits(rate_bps, one_way_prop_s):
    """CSMA/CD needs the frame to outlast the round-trip propagation time."""
    return 2 * one_way_prop_s * rate_bps


def backoff_slots(collisions, rng):
    """Binary exponential backoff: pick K in [0, 2^min(k,10) - 1]."""
    return rng.randint(0, 2 ** min(collisions, 10) - 1)


def simulate_two_stations(rng, max_attempts=16):
    """Two stations collide on their first try, then back off until they differ."""
    for attempt in range(1, max_attempts + 1):
        a, b = backoff_slots(attempt, rng), backoff_slots(attempt, rng)
        if a != b:
            return attempt, a, b
    return None


def main():
    print("=== ALOHA throughput S(G) ===")
    print(f"{'G':>5} {'pure':>8} {'slotted':>9}")
    for g in (0.25, 0.5, 1.0, 1.5, 2.0):
        print(f"{g:>5} {pure_aloha(g):>8.3f} {slotted_aloha(g):>9.3f}")

    print("\n=== CSMA/CD minimum frame size ===")
    bits = min_frame_bits(10e6, 25.6e-6)
    print(f"10 Mbps, Tp = 25.6 us -> {bits:.0f} bits = {bits / 8:.0f} bytes")

    print("\n=== Binary exponential backoff ranges ===")
    for k in (1, 2, 3, 4, 10, 12):
        print(f"after collision {k:>2}: K in [0, {2 ** min(k, 10) - 1}]")

    rng = random.Random(7)                   # fixed seed -> repeatable output
    result = simulate_two_stations(rng)
    if result:
        attempt, a, b = result
        print(f"\nStations resolved the collision on attempt {attempt}: "
              f"A waits {a} slots, B waits {b} slots")
    else:
        print("\nBoth stations gave up after 16 attempts")


if __name__ == "__main__":
    main()
