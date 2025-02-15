"""Day-15: Port classes, UDP header and a local UDP echo (socket, threading)."""
import socket
import struct
import threading


def classify_port(port):
    """Return the IANA range a port number belongs to."""
    if port <= 1023:
        return "well-known"
    return "registered" if port <= 49151 else "dynamic/ephemeral"


def udp_header(src, dst, payload):
    """Pack the 8-byte UDP header (checksum left as 0 = not used)."""
    return struct.pack("!HHHH", src, dst, 8 + len(payload), 0)


def udp_server(ready, info, count):
    """Upper-case every datagram it receives; port 0 lets the OS pick a free port."""
    srv = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    srv.bind(("127.0.0.1", 0))
    info["port"] = srv.getsockname()[1]
    srv.settimeout(3)
    ready.set()
    try:
        for _ in range(count):
            data, addr = srv.recvfrom(1024)
            srv.sendto(data.upper(), addr)
    except socket.timeout:
        pass
    finally:
        srv.close()


def main():
    print("=== Port classes ===")
    for port in (22, 53, 3306, 51000):
        print(f"  port {port:>5}: {classify_port(port)}")

    payload = b"hello"
    print("\nUDP header for 54021 -> 53:", udp_header(54021, 53, payload).hex(" "))

    ready, info = threading.Event(), {}
    messages = [b"hello udp", b"computer networks", b"port demultiplexing"]
    thread = threading.Thread(target=udp_server, args=(ready, info, len(messages)))
    thread.start()
    ready.wait()                                  # wait until the server is bound

    client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    client.settimeout(2)
    print(f"\n=== UDP echo with server on port {info['port']} ===")
    for msg in messages:
        client.sendto(msg, ("127.0.0.1", info["port"]))
        reply, _ = client.recvfrom(1024)
        print(f"  sent {msg!r:<24} got {reply!r}")
    print("  client used ephemeral port", client.getsockname()[1])
    client.close()
    thread.join()


if __name__ == "__main__":
    main()
