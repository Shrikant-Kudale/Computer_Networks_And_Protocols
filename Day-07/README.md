# Day 07 — Medium Access Control — ALOHA, CSMA/CD (Ethernet) & CSMA/CA (Wi-Fi)

**Date:** February 07, 2025 (`2025-02-07`) · **Course:** Computer Networks · **Level:** Undergraduate lab notes

[← Day-06](../Day-06/README.md) | [Repository home](../README.md) | [Day-08 →](../Day-08/README.md)

---

## 1. Concepts and Theory

### The multiple-access problem
When many stations share one channel, the **MAC sublayer** decides who may transmit and when.

### Random access protocols
- **Pure ALOHA** – send whenever ready; if no ACK, wait a random time and retry. Vulnerable period = `2 * Tf`.
- **Slotted ALOHA** – time is divided into slots; frames start only at slot boundaries. Vulnerable period = `Tf`.
- **CSMA** – listen before transmitting (carrier sense).
- **CSMA/CD** (wired Ethernet) – detect collisions while sending, stop, send a jam signal, then wait using **binary exponential backoff**. Requires a minimum frame length so a collision is seen before the frame ends.
- **CSMA/CA** (Wi-Fi) – radios cannot hear while transmitting, so they *avoid* collisions using random backoff, optional RTS/CTS and mandatory ACKs.

## 2. Key Formulas

- Pure ALOHA throughput: `S = G e^(-2G)`, max `0.184` at `G = 0.5`
- Slotted ALOHA throughput: `S = G e^(-G)`, max `0.368` at `G = 1`
- CSMA/CD minimum frame size: `L_min = 2 * Tp * R`
- Backoff after the k-th collision: choose `K` from `0 .. 2^min(k,10) - 1`, wait `K * slot` (slot = 512 bit times)

## 3. Worked Example

Ethernet at `R = 10 Mbps`, one-way `Tp = 25.6 µs` → `L_min = 2 * 25.6e-6 * 10e6 = 512 bits = 64 bytes` – exactly the classic minimum Ethernet frame.

Slotted ALOHA with `G = 1`: `S = 1 * e^-1 ≈ 0.368` → 36.8 % of slots carry a successful frame.

## 4. Python Lab — `network_lab.py`

Run it with `python network_lab.py` (Python 3.8+; the script uses only the standard library and talks only to `127.0.0.1` unless noted in its comments).

```python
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
```

## 5. Practice Questions

1. Why is slotted ALOHA twice as efficient as pure ALOHA?
2. After the 3rd collision, what range does the backoff multiplier K come from?
3. Why can Wi-Fi not use collision *detection*?

---

[← Day-06](../Day-06/README.md) | [Repository home](../README.md) | [Day-08 →](../Day-08/README.md)

## Revision Notes

- Revision 1: Added a clarifying remark to the worked example.
- Revision 2: Polished the summary and revision checklist.
- Revision 3: Fixed minor typos and improved heading consistency.
- Revision 4: Polished the summary and revision checklist.
- Revision 5: Polished the summary and revision checklist.
- Revision 6: Added a clarifying remark to the worked example.
- Revision 7: Fixed minor typos and improved heading consistency.
