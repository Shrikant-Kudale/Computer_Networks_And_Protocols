# Day 03 — Physical Layer — Transmission Media, Bandwidth, Latency & Shannon Capacity

**Date:** February 03, 2025 (`2025-02-03`) · **Course:** Computer Networks · **Level:** Undergraduate lab notes

[← Day-02](../Day-02/README.md) | [Repository home](../README.md) | [Day-04 →](../Day-04/README.md)

---

## 1. Concepts and Theory

### Transmission media
- **Guided**: twisted pair (UTP Cat5e/6), coaxial cable, optical fibre (single-mode, multi-mode).
- **Unguided**: radio, microwave, satellite, infrared.
- Fibre has the highest capacity and lowest attenuation; UTP is cheapest for LANs.

### Bandwidth, throughput and latency
- **Bandwidth** – maximum rate of a link (bits/s). **Throughput** – the rate actually achieved.
- **Latency** = transmission delay + propagation delay + queuing delay + processing delay.
- **Bandwidth-delay product (BDP)** = bits "in flight" on the link.

### Capacity limits
- **Nyquist** (noiseless channel): max bit rate depends on bandwidth and number of signal levels.
- **Shannon** (noisy channel): the absolute upper bound regardless of encoding.
- SNR is usually quoted in decibels: `SNR_dB = 10 log10(SNR)`.

## 2. Key Formulas

- Transmission delay: `Tt = L / R`
- Propagation delay: `Tp = d / v` (v ≈ 2×10^8 m/s in copper/fibre)
- Nyquist: `C = 2 B log2(L)` bits/s (`L` = signal levels)
- Shannon: `C = B log2(1 + SNR)` bits/s
- `SNR = 10^(SNR_dB / 10)`
- Bandwidth-delay product: `BDP = R * RTT` (or `R * Tp` one way)

## 3. Worked Example

Telephone channel: `B = 3000 Hz`, `SNR = 30 dB`

- `SNR = 10^(30/10) = 1000`
- `C = 3000 * log2(1001) ≈ 3000 * 9.967 ≈ 29,900 bps` (~30 kbps)

Nyquist with 4 levels on a 3000 Hz channel: `C = 2 * 3000 * log2(4) = 12,000 bps`.

## 4. Python Lab — `network_lab.py`

Run it with `python network_lab.py` (Python 3.8+; the script uses only the standard library and talks only to `127.0.0.1` unless noted in its comments).

```python
"""Day-03: Physical layer maths - delays, Nyquist and Shannon capacity."""
import math

SPEED_IN_MEDIUM = 2e8   # metres per second in copper or fibre


def db_to_ratio(db):
    """Convert a decibel value to a plain power ratio."""
    return 10 ** (db / 10)


def nyquist_capacity(bandwidth_hz, levels):
    """Maximum bit rate of a noiseless channel."""
    return 2 * bandwidth_hz * math.log2(levels)


def shannon_capacity(bandwidth_hz, snr_ratio):
    """Maximum bit rate of a noisy channel (theoretical upper bound)."""
    return bandwidth_hz * math.log2(1 + snr_ratio)


def delays(size_bits, rate_bps, distance_m):
    """Return (transmission, propagation, total) delay in seconds."""
    t_trans = size_bits / rate_bps
    t_prop = distance_m / SPEED_IN_MEDIUM
    return t_trans, t_prop, t_trans + t_prop


def bandwidth_delay_product(rate_bps, one_way_prop_s):
    """Bits 'in flight' on the link for a given round-trip time."""
    return rate_bps * 2 * one_way_prop_s


def main():
    print("=== Shannon vs. Nyquist ===")
    snr = db_to_ratio(30)
    print(f"30 dB -> SNR ratio = {snr:.0f}")
    print(f"Shannon, 3 kHz phone line : {shannon_capacity(3000, snr):,.0f} bps")
    print(f"Nyquist, 3 kHz, 4 levels  : {nyquist_capacity(3000, 4):,.0f} bps")
    print(f"Shannon, 1 MHz, SNR=63    : {shannon_capacity(1e6, 63):,.0f} bps")

    print("\n=== Delay components: 1500-byte frame ===")
    for name, rate, dist in (("LAN 100 Mbps, 100 m", 100e6, 100),
                             ("WAN 10 Mbps, 2000 km", 10e6, 2_000_000)):
        t_t, t_p, total = delays(1500 * 8, rate, dist)
        print(f"{name:<22} Tt={t_t * 1e3:8.4f} ms  Tp={t_p * 1e3:8.4f} ms  "
              f"total={total * 1e3:8.4f} ms")

    print("\n=== Bandwidth-delay product ===")
    for rate, dist in ((100e6, 2_000_000), (1e9, 10_000_000)):
        tp = dist / SPEED_IN_MEDIUM
        bdp = bandwidth_delay_product(rate, tp)
        print(f"{rate / 1e6:>6.0f} Mbps over {dist / 1000:>6.0f} km -> "
              f"BDP = {bdp / 8 / 1024:,.1f} KiB in flight")


if __name__ == "__main__":
    main()
```

## 5. Practice Questions

1. A 1 MHz channel has SNR = 63. What is its Shannon capacity?
2. A 100 Mbps link is 2000 km long (v = 2×10^8 m/s). Compute Tp and the one-way BDP.
3. Why can Nyquist's formula never exceed Shannon's limit in practice?

---

[← Day-02](../Day-02/README.md) | [Repository home](../README.md) | [Day-04 →](../Day-04/README.md)

## Revision Notes

- Revision 1: Improved readability of the protocol description.
- Revision 2: Reviewed code comments for clarity.
- Revision 3: Reviewed code comments for clarity.
- Revision 4: Improved readability of the protocol description.
- Revision 5: Improved readability of the protocol description.
- Revision 6: Re-verified the practice questions and their intent.
