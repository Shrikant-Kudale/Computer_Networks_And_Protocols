"""Day-16: TCP header packing, handshake sequence numbers and a real local connect."""
import socket
import struct
import threading

FLAGS = {"FIN": 0x01, "SYN": 0x02, "RST": 0x04, "PSH": 0x08, "ACK": 0x10, "URG": 0x20}


def tcp_segment(sport, dport, seq, ack, flags, window=65535):
    """Pack a 20-byte TCP header (checksum left as 0 for this demo)."""
    flag_bits = sum(FLAGS[f] for f in flags)
    offset_byte = 5 << 4                    # header = 5 * 4 = 20 bytes
    return struct.pack("!HHIIBBHHH", sport, dport, seq, ack, offset_byte,
                       flag_bits, window, 0, 0)


def describe(raw):
    """Decode a packed TCP header back to readable fields."""
    sport, dport, seq, ack, off, fl, win, _, _ = struct.unpack("!HHIIBBHHH", raw)
    names = [n for n, bit in FLAGS.items() if fl & bit]
    return f"{sport}->{dport} seq={seq} ack={ack} flags={','.join(names)} win={win}"


def three_way_handshake(client_isn, server_isn):
    """Return the three handshake segments with correct seq/ack numbers."""
    return [("client", tcp_segment(50000, 80, client_isn, 0, ["SYN"])),
            ("server", tcp_segment(80, 50000, server_isn, client_isn + 1, ["SYN", "ACK"])),
            ("client", tcp_segment(50000, 80, client_isn + 1, server_isn + 1, ["ACK"]))]


def teardown(c_seq, s_seq):
    """Four-step connection close initiated by the client."""
    return [("client", tcp_segment(50000, 80, c_seq, s_seq, ["FIN", "ACK"])),
            ("server", tcp_segment(80, 50000, s_seq, c_seq + 1, ["ACK"])),
            ("server", tcp_segment(80, 50000, s_seq, c_seq + 1, ["FIN", "ACK"])),
            ("client", tcp_segment(50000, 80, c_seq + 1, s_seq + 1, ["ACK"]))]


def accept_once(srv, box):
    """Accept one connection; the OS performs the real 3-way handshake."""
    conn, addr = srv.accept()
    box["peer"] = addr
    conn.close()


def main():
    print("=== Simulated 3-way handshake ===")
    for who, seg in three_way_handshake(1000, 5000):
        print(f"  {who:<6} {describe(seg)}")
    print("\n=== Simulated teardown ===")
    for who, seg in teardown(1101, 5001):
        print(f"  {who:<6} {describe(seg)}")

    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.bind(("127.0.0.1", 0))
    srv.listen(1)                                   # state: LISTEN
    box = {}
    thread = threading.Thread(target=accept_once, args=(srv, box))
    thread.start()
    cli = socket.create_connection(srv.getsockname(), timeout=3)   # SYN, SYN-ACK, ACK
    print("\n=== Real loopback connection ===")
    print("  client socket:", cli.getsockname(), "->", cli.getpeername())
    thread.join()
    print("  server saw peer:", box["peer"])
    cli.close()
    srv.close()


if __name__ == "__main__":
    main()
