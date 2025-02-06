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
