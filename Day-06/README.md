# Day 06 — Flow & Error Control — Stop-and-Wait, Go-Back-N & Selective Repeat

**Date:** February 06, 2025 (`2025-02-06`) · **Course:** Computer Networks · **Level:** Undergraduate lab notes

[← Day-05](../Day-05/README.md) | [Repository home](../README.md) | [Day-07 →](../Day-07/README.md)

---

## 1. Concepts and Theory

### Flow control vs. error control
- **Flow control** stops a fast sender from overwhelming a slow receiver.
- **Error control** recovers from lost or corrupted frames using ACKs, timeouts and retransmission (**ARQ** – Automatic Repeat reQuest).

### ARQ protocols
| Protocol | Sender window | Receiver window | On loss of frame *i* |
|---|---|---|---|
| Stop-and-Wait | 1 | 1 | Timeout, resend frame *i* |
| Go-Back-N (GBN) | up to `2^m - 1` | 1 | Resend frame *i* **and all after it** |
| Selective Repeat (SR) | up to `2^(m-1)` | same as sender | Resend only frame *i* |

`m` = number of sequence-number bits. GBN is simple but wasteful; SR needs receiver buffering and more complex logic.

## 2. Key Formulas

- `a = Tp / Tt` (propagation / transmission time)
- Stop-and-Wait utilisation: `U = 1 / (1 + 2a)`
- GBN / SR utilisation: `U = min(1, W / (1 + 2a))`
- Max window sizes: GBN `2^m - 1`, SR `2^(m-1)`
- Throughput = `U * R`

## 3. Worked Example

`Tt = 1 ms`, `Tp = 24.5 ms` → `a = 24.5`, `1 + 2a = 50`

- Stop-and-Wait: `U = 1/50 = 2 %`
- GBN with `W = 25`: `U = 25/50 = 50 %`
- To reach 100 % you need `W = 50` frames in flight.

## 4. Python Lab — `network_lab.py`

Run it with `python network_lab.py` (Python 3.8+; the script uses only the standard library and talks only to `127.0.0.1` unless noted in its comments).

```python
"""Day-06: Utilisation formulas and a loss simulation of Stop-and-Wait, GBN, SR."""


def utilisation(window, a):
    """Link utilisation for window size W and a = Tp / Tt."""
    return min(1.0, window / (1 + 2 * a))


def stop_and_wait(total, lost):
    """Each lost frame is sent twice; every frame needs its own ACK."""
    return total + len(lost)


def go_back_n(total, window, lost):
    """Count transmissions; a loss forces a resend from the lost frame onward."""
    lost, base, sent = set(lost), 0, 0
    while base < total:
        end = min(base + window, total)
        sent += end - base                       # whole window goes out
        bad = [f for f in range(base, end) if f in lost]
        if bad:
            lost.discard(bad[0])                 # retransmission will succeed
            base = bad[0]                        # go back to the lost frame
        else:
            base = end
    return sent


def selective_repeat(total, lost):
    """Only the lost frames are sent a second time."""
    return total + len(lost)


def main():
    a = 24.5
    print("=== Utilisation (a = 24.5) ===")
    print(f"Stop-and-Wait : {utilisation(1, a):.1%}")
    for w in (7, 25, 50):
        print(f"Window {w:>2}     : {utilisation(w, a):.1%}")

    total, window, lost = 12, 4, [3, 8]
    print(f"\n=== Simulation: {total} frames, window {window}, lost first try: {lost} ===")
    print("Stop-and-Wait transmissions :", stop_and_wait(total, lost))
    print("Go-Back-N transmissions     :", go_back_n(total, window, lost))
    print("Selective Repeat            :", selective_repeat(total, lost))

    print("\n=== Max window by sequence-number bits ===")
    for m in (2, 3, 4):
        print(f"m={m}: GBN max = {2 ** m - 1:>2}, SR max = {2 ** (m - 1):>2}")


if __name__ == "__main__":
    main()
```

## 5. Practice Questions

1. With 3-bit sequence numbers, what are the maximum window sizes for GBN and SR?
2. Frame 3 is lost in GBN with window 4 (frames 0-5 total). Which frames are retransmitted?
3. Why does SR need a larger receiver buffer than GBN?

---

[← Day-05](../Day-05/README.md) | [Repository home](../README.md) | [Day-07 →](../Day-07/README.md)

## Revision Notes

- Revision 1: Polished the summary and revision checklist.
- Revision 2: Polished the summary and revision checklist.
- Revision 3: Added a clarifying remark to the worked example.
- Revision 4: Re-verified the practice questions and their intent.
- Revision 5: Added a clarifying remark to the worked example.
