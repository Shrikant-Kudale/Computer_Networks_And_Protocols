# Day 05 — Error Detection & Correction — Parity, Checksum & CRC (`zlib.crc32`)

**Date:** February 05, 2025 (`2025-02-05`) · **Course:** Computer Networks · **Level:** Undergraduate lab notes

[← Day-04](../Day-04/README.md) | [Repository home](../README.md) | [Day-06 →](../Day-06/README.md)

---

## 1. Concepts and Theory

### Why errors happen
Noise, attenuation and interference can flip bits. Receivers need to **detect** (and sometimes **correct**) them.

### Techniques
- **Parity bit** – one extra bit makes the count of 1s even (even parity) or odd. Detects any single-bit error; misses double-bit errors.
- **Internet checksum** – sum 16-bit words using one's-complement arithmetic and invert the result. Used by IP, TCP, UDP and ICMP.
- **CRC (Cyclic Redundancy Check)** – treat data as a polynomial and divide by a generator polynomial; the remainder is the CRC. Ethernet uses CRC-32 (`zlib.crc32` in Python). Detects all burst errors up to the CRC length.
- **Hamming code** – adds parity bits at power-of-two positions so a single-bit error can be located and **corrected**.

## 2. Key Formulas

- Hamming parity bits `r` for `m` data bits: `2^r >= m + r + 1`
- Hamming distance `d`: detects `d-1` errors, corrects `floor((d-1)/2)` errors
- CRC with generator of degree `r` appends `r` bits (CRC-32 → 32 bits)
- Checksum verification: sum of all words *including* the checksum = `0xFFFF`

## 3. Worked Example

Even parity for data `1011001` (four 1s) → parity bit `0` → codeword `10110010`.

Hamming(7,4) for data bits `d1 d2 d3 d4 = 1 0 1 1`:
- `p1 = d1^d2^d4 = 1^0^1 = 0`, `p2 = d1^d3^d4 = 1^1^1 = 1`, `p3 = d2^d3^d4 = 0^1^1 = 0`
- Codeword (p1 p2 d1 p3 d2 d3 d4) = `0 1 1 0 0 1 1`

## 4. Python Lab — `network_lab.py`

Run it with `python network_lab.py` (Python 3.8+; the script uses only the standard library and talks only to `127.0.0.1` unless noted in its comments).

```python
"""Day-05: Parity, Internet checksum, CRC-32 (zlib) and Hamming(7,4)."""
import zlib


def even_parity_bit(bits):
    """Return the parity bit that makes the number of 1s even."""
    return str(bits.count("1") % 2)


def internet_checksum(data):
    """16-bit one's-complement checksum as used by IP/TCP/UDP."""
    if len(data) % 2:
        data += b"\x00"                       # pad to a whole 16-bit word
    total = 0
    for i in range(0, len(data), 2):
        total += (data[i] << 8) | data[i + 1]
        total = (total & 0xFFFF) + (total >> 16)   # fold the carry back in
    return ~total & 0xFFFF


def crc32_hex(data):
    """CRC-32 of the data, the same polynomial Ethernet uses."""
    return f"{zlib.crc32(data) & 0xFFFFFFFF:08x}"


def hamming74_encode(d):
    """Encode 4 data bits [d1,d2,d3,d4] into 7 bits [p1,p2,d1,p3,d2,d3,d4]."""
    d1, d2, d3, d4 = d
    p1, p2, p3 = d1 ^ d2 ^ d4, d1 ^ d3 ^ d4, d2 ^ d3 ^ d4
    return [p1, p2, d1, p3, d2, d3, d4]


def hamming74_correct(c):
    """Locate and fix a single-bit error; return (corrected, error_position)."""
    c = c[:]
    s1 = c[0] ^ c[2] ^ c[4] ^ c[6]
    s2 = c[1] ^ c[2] ^ c[5] ^ c[6]
    s3 = c[3] ^ c[4] ^ c[5] ^ c[6]
    pos = s1 + 2 * s2 + 4 * s3               # 0 means no error
    if pos:
        c[pos - 1] ^= 1
    return c, pos


def main():
    data_bits = "1011001"
    print("Even parity bit for", data_bits, "->", even_parity_bit(data_bits))

    message = b"Computer Networks"
    good = internet_checksum(message)
    bad = internet_checksum(b"Computer Netwarks")
    print(f"\nInternet checksum : 0x{good:04x}")
    print(f"Corrupted message : 0x{bad:04x} ({'detected' if good != bad else 'MISSED'})")

    print("\nCRC-32 original   :", crc32_hex(message))
    print("CRC-32 corrupted  :", crc32_hex(b"Computer Netwarks"))

    code = hamming74_encode([1, 0, 1, 1])
    print("\nHamming codeword  :", code)
    received = code[:]
    received[4] ^= 1                         # flip bit 5 in transit
    fixed, pos = hamming74_correct(received)
    print("Received (1 error):", received)
    print(f"Error at position {pos}, corrected -> {fixed}, match = {fixed == code}")


if __name__ == "__main__":
    main()
```

## 5. Practice Questions

1. Why can a single parity bit not detect two flipped bits?
2. Using Hamming(7,4), encode the data `1 1 0 0`.
3. Why do Ethernet frames use a CRC while IP headers use a simple checksum?

---

[← Day-04](../Day-04/README.md) | [Repository home](../README.md) | [Day-06 →](../Day-06/README.md)

## Revision Notes

- Revision 1: Added a clarifying remark to the worked example.
- Revision 2: Re-read the theory section and tightened the wording.
- Revision 3: Fixed minor typos and improved heading consistency.
- Revision 4: Improved readability of the protocol description.
- Revision 5: Fixed minor typos and improved heading consistency.
- Revision 6: Re-verified the practice questions and their intent.
- Revision 7: Cross-checked formulas against the lecture slides.
