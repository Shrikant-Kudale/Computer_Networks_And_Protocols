"""Day-12: IPv6 notation, address types, EUI-64 and the 40-byte header."""
import ipaddress
import socket
import struct


def eui64_link_local(mac):
    """Build a link-local IPv6 address from a MAC using EUI-64."""
    octets = [int(x, 16) for x in mac.split(":")]
    octets[0] ^= 0x02                                   # flip the U/L bit
    iid = octets[:3] + [0xFF, 0xFE] + octets[3:]       # insert FF:FE in the middle
    iid_int = int.from_bytes(bytes(iid), "big")
    return ipaddress.IPv6Address((0xFE80 << 112) | iid_int)


def address_kind(text):
    """Classify an IPv6 address."""
    ip = ipaddress.IPv6Address(text)
    if ip.is_loopback:
        return "loopback"
    if ip.is_link_local:
        return "link-local"
    if ip.is_multicast:
        return "multicast"
    if ip in ipaddress.ip_network("fc00::/7"):
        return "unique-local"
    return "global unicast" if ip in ipaddress.ip_network("2000::/3") else "other"


def build_ipv6_header(src, dst, payload_len, next_header=6, hop_limit=64):
    """Pack the fixed 40-byte IPv6 header."""
    first_word = (6 << 28) | (0 << 20) | 0              # version, traffic class, flow label
    return struct.pack("!IHBB16s16s", first_word, payload_len, next_header, hop_limit,
                       socket.inet_pton(socket.AF_INET6, src),
                       socket.inet_pton(socket.AF_INET6, dst))


def main():
    addr = ipaddress.IPv6Address("2001:0db8:0000:0000:0000:0000:0000:0001")
    print("Compressed:", addr.compressed)
    print("Exploded  :", addr.exploded)

    print("\nAddress types:")
    for text in ("::1", "fe80::1", "ff02::1", "fd12:3456::1", "2001:db8::1"):
        print(f"  {text:<14} {address_kind(text)}")

    print("\nEUI-64 link-local for 00:1A:2B:3C:4D:5E ->", eui64_link_local("00:1A:2B:3C:4D:5E"))

    hdr = build_ipv6_header("2001:db8::1", "2001:db8::2", payload_len=20)
    print(f"\nIPv6 header is {len(hdr)} bytes:", hdr.hex(" ", 4))

    print("\nDual-stack lookup for 'localhost' (families your OS offers):")
    try:
        families = {info[0].name for info in socket.getaddrinfo("localhost", 80, proto=socket.IPPROTO_TCP)}
        print(" ", sorted(families))
    except socket.gaierror as exc:
        print("  lookup failed:", exc)


if __name__ == "__main__":
    main()
