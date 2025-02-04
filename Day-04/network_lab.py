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
