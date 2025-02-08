"""Day-08: Build/parse an IPv4 header with struct and fragment a datagram."""
import socket
import struct

HEADER_FMT = "!BBHHHBBH4s4s"      # 20-byte IPv4 header, network byte order


def checksum(data):
    """16-bit one's-complement checksum of the header."""
    total = sum((data[i] << 8) | data[i + 1] for i in range(0, len(data), 2))
    while total >> 16:
        total = (total & 0xFFFF) + (total >> 16)
    return ~total & 0xFFFF


def build_header(src, dst, payload_len, ident, flags=0, offset=0, ttl=64, proto=6):
    """Pack an IPv4 header and fill in the checksum."""
    ver_ihl = (4 << 4) | 5
    flags_offset = (flags << 13) | offset
    fields = (ver_ihl, 0, 20 + payload_len, ident, flags_offset, ttl, proto, 0,
              socket.inet_aton(src), socket.inet_aton(dst))
    raw = struct.pack(HEADER_FMT, *fields)
    chk = checksum(raw)
    return raw[:10] + struct.pack("!H", chk) + raw[12:]


def parse_header(raw):
    """Unpack the fixed 20-byte header into a readable dictionary."""
    v_ihl, _, tot, ident, fo, ttl, proto, chk, src, dst = struct.unpack(HEADER_FMT, raw[:20])
    return {"version": v_ihl >> 4, "ihl": v_ihl & 0xF, "total_len": tot, "id": ident,
            "DF": (fo >> 14) & 1, "MF": (fo >> 13) & 1, "offset": fo & 0x1FFF,
            "ttl": ttl, "proto": proto, "checksum": hex(chk),
            "src": socket.inet_ntoa(src), "dst": socket.inet_ntoa(dst)}


def fragment(payload_len, mtu, header_len=20):
    """Return (offset_field, data_len, more_fragments) for every fragment."""
    max_data = (mtu - header_len) // 8 * 8      # must be a multiple of 8
    frags, sent = [], 0
    while sent < payload_len:
        size = min(max_data, payload_len - sent)
        more = 1 if sent + size < payload_len else 0
        frags.append((sent // 8, size, more))
        sent += size
    return frags


def main():
    hdr = build_header("192.168.1.10", "10.0.0.5", payload_len=3980, ident=0x1234)
    print("Header bytes:", hdr.hex(" "))
    for key, value in parse_header(hdr).items():
        print(f"  {key:<10} {value}")
    print("Checksum verifies:", checksum(hdr) == 0)

    print("\nFragmenting 3980 bytes of data over MTU 1500:")
    for off, size, mf in fragment(3980, 1500):
        print(f"  offset={off:<4} data={size:<5} MF={mf}")


if __name__ == "__main__":
    main()
