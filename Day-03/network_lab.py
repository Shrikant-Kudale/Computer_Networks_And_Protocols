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
