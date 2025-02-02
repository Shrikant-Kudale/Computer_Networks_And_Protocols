"""Day-02: OSI vs. TCP/IP layers and a toy encapsulation / decapsulation demo."""

OSI_LAYERS = [
    (7, "Application", "HTTP, DNS, SMTP"),
    (6, "Presentation", "TLS, JSON, JPEG"),
    (5, "Session", "RPC, NetBIOS"),
    (4, "Transport", "TCP, UDP"),
    (3, "Network", "IP, ICMP"),
    (2, "Data Link", "Ethernet, Wi-Fi"),
    (1, "Physical", "Cables, radio"),
]

# Which TCP/IP layer each OSI layer number belongs to
TCPIP_MAP = {7: "Application", 6: "Application", 5: "Application",
             4: "Transport", 3: "Internet", 2: "Network Access", 1: "Network Access"}


def encapsulate(data, headers):
    """Wrap data with one text header per layer; the last layer adds a trailer."""
    pdu = data
    log = [("Application data", len(pdu))]
    for name, hdr_len in headers:
        pdu = f"[{name}:{hdr_len}B]".encode() + pdu
        log.append((f"+ {name} header", len(pdu)))
    return pdu, log


def decapsulate(pdu, layer_names):
    """Strip the outermost header for each layer, going back up the stack."""
    for name in layer_names:
        tag = pdu[: pdu.index(b"]") + 1]
        assert tag.startswith(f"[{name}".encode()), f"unexpected header {tag!r}"
        pdu = pdu[len(tag):]
    return pdu


def main():
    print("OSI layer -> TCP/IP layer")
    for num, name, proto in OSI_LAYERS:
        print(f"  {num} {name:<12} -> {TCPIP_MAP[num]:<15} e.g. {proto}")

    message = b"GET / HTTP/1.1"
    headers = [("TCP", 20), ("IPv4", 20), ("Ethernet", 14)]
    frame, log = encapsulate(message, headers)

    print("\nEncapsulation (sizes include the printable tags of this toy model):")
    for step, size in log:
        print(f"  {step:<20} {size:>3} bytes")

    real_size = len(message) + sum(h for _, h in headers) + 4  # + 4 B Ethernet FCS
    overhead = (real_size - len(message)) / real_size * 100
    print(f"\nReal frame size = {real_size} B, header overhead = {overhead:.1f}%")

    recovered = decapsulate(frame, [n for n, _ in reversed(headers)])
    print("Recovered payload:", recovered.decode())


if __name__ == "__main__":
    main()
