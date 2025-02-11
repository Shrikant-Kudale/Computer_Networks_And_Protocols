"""Day-11: ARP packet, ICMP echo packet and a simulated traceroute (no raw sockets)."""
import socket
import struct

ARP_FMT = "!HHBBH6s4s6s4s"       # 28-byte ARP packet for IPv4 over Ethernet


def mac_bytes(mac):
    """'00:1A:2B:3C:4D:5E' -> 6 raw bytes."""
    return bytes(int(part, 16) for part in mac.split(":"))


def build_arp(opcode, sha, spa, tha, tpa):
    """Pack an ARP request (opcode 1) or reply (opcode 2)."""
    return struct.pack(ARP_FMT, 1, 0x0800, 6, 4, opcode, mac_bytes(sha),
                       socket.inet_aton(spa), mac_bytes(tha), socket.inet_aton(tpa))


def parse_arp(raw):
    """Unpack an ARP packet into readable values."""
    _, _, _, _, op, sha, spa, tha, tpa = struct.unpack(ARP_FMT, raw)
    fmt = lambda m: ":".join(f"{b:02X}" for b in m)
    return {"op": "request" if op == 1 else "reply", "sender_mac": fmt(sha),
            "sender_ip": socket.inet_ntoa(spa), "target_mac": fmt(tha),
            "target_ip": socket.inet_ntoa(tpa)}


def icmp_checksum(data):
    """Internet checksum used by ICMP."""
    if len(data) % 2:
        data += b"\x00"
    total = sum((data[i] << 8) | data[i + 1] for i in range(0, len(data), 2))
    while total >> 16:
        total = (total & 0xFFFF) + (total >> 16)
    return ~total & 0xFFFF


def build_echo_request(ident, seq, payload=b"lab-ping"):
    """ICMP type 8 (echo request) with a valid checksum."""
    header = struct.pack("!BBHHH", 8, 0, 0, ident, seq)
    chk = icmp_checksum(header + payload)
    return struct.pack("!BBHHH", 8, 0, chk, ident, seq) + payload


def simulate_traceroute(path, max_ttl=8):
    """Each TTL expires one hop further along the (simulated) path."""
    for ttl in range(1, max_ttl + 1):
        if ttl < len(path):
            print(f"  TTL={ttl}: ICMP Time Exceeded from {path[ttl - 1]}")
        else:
            print(f"  TTL={ttl}: Echo Reply from {path[-1]}  (destination reached)")
            break


def main():
    req = build_arp(1, "00:1A:2B:3C:4D:5E", "192.168.1.10", "00:00:00:00:00:00", "192.168.1.1")
    print("ARP request length:", len(req), "bytes ->", parse_arp(req))
    rep = build_arp(2, "AA:BB:CC:DD:EE:FF", "192.168.1.1", "00:1A:2B:3C:4D:5E", "192.168.1.10")
    print("ARP reply         :", parse_arp(rep))

    echo = build_echo_request(ident=0x42, seq=1)
    print("\nICMP echo request :", echo.hex(" "))
    print("Checksum valid    :", icmp_checksum(echo) == 0)

    print("\nSimulated traceroute to 203.0.113.9:")
    simulate_traceroute(["192.168.1.1", "10.20.0.1", "172.16.5.1", "203.0.113.9"])


if __name__ == "__main__":
    main()
