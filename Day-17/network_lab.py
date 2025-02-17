"""Day-17: Sliding-window throughput and a cwnd simulation (Tahoe vs. Reno)."""


def simulate(rounds, ssthresh, loss_rounds, variant):
    """Return the cwnd (in MSS) at the start of each RTT round."""
    cwnd, trace = 1, []
    for rtt in range(1, rounds + 1):
        trace.append(cwnd)
        if rtt in loss_rounds:                    # loss detected at the end of this round
            ssthresh = max(cwnd // 2, 2)          # multiplicative decrease
            cwnd = 1 if variant == "tahoe" else ssthresh
        elif cwnd < ssthresh:
            cwnd = min(cwnd * 2, ssthresh)        # slow start: double per RTT
        else:
            cwnd += 1                             # congestion avoidance: +1 MSS per RTT
    return trace


def throughput_bps(window_segments, mss_bytes, rtt_s):
    """Steady-state throughput of a sliding window sender."""
    return window_segments * mss_bytes * 8 / rtt_s


def usable_window(cwnd, rwnd):
    """The sender is limited by whichever window is smaller."""
    return min(cwnd, rwnd)


def main():
    rounds, ssthresh, loss = 18, 16, {10}
    tahoe = simulate(rounds, ssthresh, loss, "tahoe")
    reno = simulate(rounds, ssthresh, loss, "reno")

    print("=== cwnd (MSS) per RTT, loss detected in RTT 10 ===")
    print(f"{'RTT':>4} {'Tahoe':>6} {'Reno':>6}")
    for rtt, (a, b) in enumerate(zip(tahoe, reno), start=1):
        mark = "  <- loss" if rtt in loss else ""
        print(f"{rtt:>4} {a:>6} {b:>6}{mark}")

    print("\n=== Throughput = W * MSS / RTT ===")
    for window in (1, 10, 20, 64):
        mbps = throughput_bps(window, 1460, 0.1) / 1e6
        print(f"  W={window:>2} segments -> {mbps:7.3f} Mbps (MSS 1460 B, RTT 100 ms)")

    print("\n=== Flow control vs. congestion control ===")
    for cwnd, rwnd in ((20, 8), (4, 32)):
        limit = "receiver (rwnd)" if rwnd < cwnd else "network (cwnd)"
        print(f"  cwnd={cwnd:>2}, rwnd={rwnd:>2} -> usable={usable_window(cwnd, rwnd):>2}, limited by {limit}")


if __name__ == "__main__":
    main()
