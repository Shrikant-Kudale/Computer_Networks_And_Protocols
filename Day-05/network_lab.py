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
