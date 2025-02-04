# Day 04 — Data Link Layer — Framing, Byte/Bit Stuffing & MAC Addressing

**Date:** February 04, 2025 (`2025-02-04`) · **Course:** Computer Networks · **Level:** Undergraduate lab notes

[← Day-03](../Day-03/README.md) | [Repository home](../README.md) | [Day-05 →](../Day-05/README.md)

---

## 1. Concepts and Theory

### Services of the data link layer
Framing, physical (MAC) addressing, error detection, flow control and medium access. The unit of data is the **frame**.

### Framing methods
- **Character count**, **flag bytes with byte stuffing**, **flag bits with bit stuffing**, and physical-layer coding violations.
- **Byte stuffing**: a flag byte (e.g. `0x7E`) marks frame boundaries. If the flag or escape byte (`0x7D`) appears in the data, an **ESC** byte is inserted before it.
- **Bit stuffing** (HDLC): flag is `01111110`. The sender inserts a `0` after every five consecutive `1`s in the data; the receiver removes it.

### MAC addresses
A MAC address is 48 bits, written as six hex bytes (`00:1A:2B:3C:4D:5E`).
- First 24 bits = **OUI** (vendor); last 24 bits = device-specific.
- Least significant bit of the first byte: `0` = unicast, `1` = multicast. `FF:FF:FF:FF:FF:FF` = broadcast.
- Second least significant bit: `0` = globally unique, `1` = locally administered.

## 2. Key Formulas

- Number of MAC addresses: `2^48 ≈ 2.8 × 10^14`
- Bit-stuffing overhead in the worst case (all ones): 1 extra bit per 5 data bits → `20 %`
- Byte-stuffed length = `original length + count(FLAG) + count(ESC)`

## 3. Worked Example

Byte stuffing with `FLAG=0x7E`, `ESC=0x7D`:

- Data `41 7E 42 7D 43` → stuffed `41 7D 7E 42 7D 7D 43`

Bit stuffing: data `0111111011111` →
`011111` then stuff `0` → `0111110` `11` ... The run of six 1s is broken so the flag pattern never appears inside data.

## 4. Python Lab — `network_lab.py`

Run it with `python network_lab.py` (Python 3.8+; the script uses only the standard library and talks only to `127.0.0.1` unless noted in its comments).

```python
"""Day-04: Framing (byte and bit stuffing) and MAC address handling."""
import re

FLAG, ESC = 0x7E, 0x7D


def byte_stuff(data):
    """Wrap data in FLAG bytes, escaping any FLAG/ESC found inside."""
    out = bytearray([FLAG])
    for b in data:
        if b in (FLAG, ESC):
            out.append(ESC)          # escape the special byte
        out.append(b)
    out.append(FLAG)
    return bytes(out)


def byte_unstuff(frame):
    """Remove the framing flags and undo escaping."""
    out, escaped = bytearray(), False
    for b in frame[1:-1]:
        if b == ESC and not escaped:
            escaped = True               # next byte is data, not a delimiter
            continue
        out.append(b)
        escaped = False
    return bytes(out)


def bit_stuff(bits):
    """Insert a 0 after every run of five consecutive 1s."""
    out, ones = "", 0
    for bit in bits:
        out += bit
        ones = ones + 1 if bit == "1" else 0
        if ones == 5:
            out += "0"
            ones = 0
    return out


def bit_unstuff(bits):
    """Remove the 0 that follows every run of five consecutive 1s."""
    return bits.replace("111110", "11111")


def describe_mac(mac):
    """Parse a MAC address and report its basic properties."""
    if not re.fullmatch(r"([0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}", mac):
        return f"{mac}: invalid MAC address"
    first = int(re.split(r"[:-]", mac)[0], 16)
    cast = "multicast/broadcast" if first & 0x01 else "unicast"
    scope = "locally administered" if first & 0x02 else "globally unique"
    oui = mac.upper().replace("-", ":")[:8]
    return f"{mac}: {cast}, {scope}, OUI={oui}"


def main():
    data = bytes([0x41, 0x7E, 0x42, 0x7D, 0x43])
    frame = byte_stuff(data)
    print("Data      :", data.hex(" "))
    print("Stuffed   :", frame.hex(" "))
    print("Recovered :", byte_unstuff(frame).hex(" "), "-> OK" if byte_unstuff(frame) == data else "-> FAIL")

    bits = "0111111011111100"
    stuffed = bit_stuff(bits)
    print("\nBits      :", bits)
    print("Stuffed   :", stuffed)
    print("Recovered :", bit_unstuff(stuffed), "-> OK" if bit_unstuff(stuffed) == bits else "-> FAIL")

    print()
    for mac in ("00:1A:2B:3C:4D:5E", "01:00:5E:00:00:FB", "FF:FF:FF:FF:FF:FF", "zz:11"):
        print(describe_mac(mac))


if __name__ == "__main__":
    main()
```

## 5. Practice Questions

1. Byte-stuff the data `7E 7E 7D` using FLAG=7E and ESC=7D.
2. Bit-stuff `1111111111`. How many bits are added?
3. Is `01:00:5E:00:00:FB` unicast or multicast? How can you tell?

---

[← Day-03](../Day-03/README.md) | [Repository home](../README.md) | [Day-05 →](../Day-05/README.md)

## Revision Notes

- Revision 1: Re-verified the practice questions and their intent.
- Revision 2: Re-read the theory section and tightened the wording.
- Revision 3: Fixed minor typos and improved heading consistency.
- Revision 4: Re-read the theory section and tightened the wording.
- Revision 5: Reviewed code comments for clarity.
- Revision 6: Polished the summary and revision checklist.
- Revision 7: Polished the summary and revision checklist.
