# Day 17 — TCP Flow Control (Sliding Window) & Congestion Control (Slow Start, AIMD)

**Date:** February 17, 2025 (`2025-02-17`) · **Course:** Computer Networks · **Level:** Undergraduate lab notes

[← Day-16](../Day-16/README.md) | [Repository home](../README.md) | [Day-18 →](../Day-18/README.md)

---

## 1. Concepts and Theory

### Flow control – protecting the receiver
The receiver advertises a **receive window (rwnd)** in every ACK. The sender may have at most `rwnd` unacknowledged bytes in flight (**sliding window**). If `rwnd = 0` the sender pauses and probes with window-probe segments.

### Congestion control – protecting the network
The sender keeps a **congestion window (cwnd)**. The usable window is `min(cwnd, rwnd)`.
- **Slow start** – `cwnd` starts at 1 MSS and **doubles every RTT** until it reaches `ssthresh`.
- **Congestion avoidance (AIMD)** – above `ssthresh`, **add** 1 MSS per RTT (additive increase).
- **Loss reaction** – multiplicative decrease: `ssthresh = cwnd / 2`.
  - **Tahoe**: on any loss set `cwnd = 1` and restart slow start.
  - **Reno**: on 3 duplicate ACKs (fast retransmit/recovery) set `cwnd = ssthresh`; on timeout `cwnd = 1`.

## 2. Key Formulas

- Usable window = `min(cwnd, rwnd)`
- Throughput ≈ `W * MSS / RTT`
- Slow start: `cwnd(t+1) = 2 * cwnd(t)` until `ssthresh`
- Congestion avoidance: `cwnd(t+1) = cwnd(t) + 1`
- On loss: `ssthresh = max(cwnd / 2, 2)`

## 3. Worked Example

Start `cwnd = 1`, `ssthresh = 16`, no loss:
`1, 2, 4, 8, 16, 17, 18, 19, ...` (slow start for 4 RTTs, then +1 per RTT).

With `MSS = 1460 B`, `RTT = 100 ms`, `cwnd = 20`: throughput ≈ `20 * 1460 * 8 / 0.1 = 2.336 Mbps`.

## 4. Python Lab — `network_lab.py`

Run it with `python network_lab.py` (Python 3.8+; the script uses only the standard library and talks only to `127.0.0.1` unless noted in its comments).

```python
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
```

## 5. Practice Questions

1. Why is slow start called "slow" although it grows exponentially?
2. If rwnd = 8 KB and cwnd = 20 KB, how much data can be in flight?
3. Compare Tahoe and Reno behaviour after a triple duplicate ACK.

---

[← Day-16](../Day-16/README.md) | [Repository home](../README.md) | [Day-18 →](../Day-18/README.md)

## Revision Notes

- Revision 1: Cross-checked formulas against the lecture slides.
- Revision 2: Re-verified the practice questions and their intent.
- Revision 3: Cross-checked formulas against the lecture slides.
- Revision 4: Cross-checked formulas against the lecture slides.
- Revision 5: Reviewed code comments for clarity.
