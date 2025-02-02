# Day 02 — The 7-Layer OSI Reference Model vs. 4-Layer TCP/IP Stack

**Date:** February 02, 2025 (`2025-02-02`) · **Course:** Computer Networks · **Level:** Undergraduate lab notes

[← Day-01](../Day-01/README.md) | [Repository home](../README.md) | [Day-03 →](../Day-03/README.md)

---

## 1. Concepts and Theory

### OSI reference model (7 layers)
| # | Layer | Job | Example PDU / protocol |
|---|---|---|---|
| 7 | Application | Services for user programs | HTTP, DNS, SMTP |
| 6 | Presentation | Encoding, compression, encryption | TLS, JSON, JPEG |
| 5 | Session | Dialog control, checkpoints | NetBIOS, RPC |
| 4 | Transport | End-to-end delivery, ports | TCP segment, UDP datagram |
| 3 | Network | Logical addressing, routing | IP packet |
| 2 | Data Link | Framing, MAC addressing | Ethernet frame |
| 1 | Physical | Bits on the medium | Cables, radio, voltage |

### TCP/IP model (4 layers)
**Application** (OSI 5-7) → **Transport** (OSI 4) → **Internet** (OSI 3) → **Network Access / Link** (OSI 1-2).

### Encapsulation
Going **down** the stack each layer adds its own header (the data link layer also adds a trailer). Going **up**, each layer strips its header (*decapsulation*). OSI is a teaching/reference model; TCP/IP is the model the real Internet follows.

## 2. Key Formulas

- Frame size on the wire = `payload + transport hdr + IP hdr + frame hdr + frame trailer`
- Header overhead % = `(total header bytes / total frame bytes) * 100`
- Typical minimum headers: TCP 20 B, UDP 8 B, IPv4 20 B, Ethernet 14 B + 4 B FCS

## 3. Worked Example

Send **100 bytes** of application data with TCP over IPv4 on Ethernet:

- Segment = `100 + 20 = 120 B` → Packet = `120 + 20 = 140 B` → Frame = `140 + 14 + 4 = 158 B`
- Overhead = `58 / 158 = 36.7 %` – small messages pay a heavy header tax.

## 4. Python Lab — `network_lab.py`

Run it with `python network_lab.py` (Python 3.8+; the script uses only the standard library and talks only to `127.0.0.1` unless noted in its comments).

```python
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
```

## 5. Practice Questions

1. Which OSI layers collapse into the TCP/IP Application layer?
2. At which layer does a switch operate? A router? A hub?
3. Compute the overhead percentage for 1,000 bytes of data sent with UDP over IPv4 on Ethernet.

---

[← Day-01](../Day-01/README.md) | [Repository home](../README.md) | [Day-03 →](../Day-03/README.md)

## Revision Notes

- Revision 1: Reviewed code comments for clarity.
- Revision 2: Cross-checked formulas against the lecture slides.
- Revision 3: Improved readability of the protocol description.
- Revision 4: Polished the summary and revision checklist.
- Revision 5: Cross-checked formulas against the lecture slides.
- Revision 6: Improved readability of the protocol description.
