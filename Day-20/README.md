# Day 20 — DHCP DORA Process & Dynamic IP Lease Management

**Date:** February 20, 2025 (`2025-02-20`) · **Course:** Computer Networks · **Level:** Undergraduate lab notes

[← Day-19](../Day-19/README.md) | [Repository home](../README.md) | [Day-21 →](../Day-21/README.md)

---

## 1. Concepts and Theory

### What DHCP does
The **Dynamic Host Configuration Protocol** automatically gives hosts an IP address, subnet mask, default gateway, DNS servers and a **lease time**. It runs over UDP: server port **67**, client port **68**.

### DORA process
1. **Discover** – client broadcasts (src `0.0.0.0`, dst `255.255.255.255`) looking for servers.
2. **Offer** – server proposes an address from its pool.
3. **Request** – client broadcasts a request for the offered address (also tells other servers it declined their offers).
4. **Acknowledge** – server confirms and starts the lease.

### Lease lifecycle
- **T1 = 50 %** of the lease: client unicasts a **renewal** to the same server.
- **T2 = 87.5 %**: client broadcasts a **rebind** to any server.
- At expiry the client must stop using the address. A client can send **Release** early.
- **Reservations** bind a MAC address to a fixed IP.

## 2. Key Formulas

- Renewal time `T1 = 0.5 * lease`; rebinding time `T2 = 0.875 * lease`
- Pool size = number of usable hosts minus excluded/reserved addresses
- Lease expiry = `grant time + lease duration`

## 3. Worked Example

Pool `192.168.1.100 – 192.168.1.110`, lease = 8 h (28,800 s):
- Client `AA:..:01` gets `.100`, renews at `4 h`, rebinds at `7 h`.
- If all 11 addresses are leased, the next Discover receives no Offer (pool exhausted).

## 4. Python Lab — `network_lab.py`

Run it with `python network_lab.py` (Python 3.8+; the script uses only the standard library and talks only to `127.0.0.1` unless noted in its comments).

```python
"""Day-20: DHCP DORA exchange and lease management (pure simulation)."""
import ipaddress


class DhcpServer:
    """Hand out addresses from a pool and track their leases."""

    def __init__(self, first, last, lease_s=28800):
        start, end = int(ipaddress.ip_address(first)), int(ipaddress.ip_address(last))
        self.pool = [str(ipaddress.ip_address(i)) for i in range(start, end + 1)]
        self.lease_s = lease_s
        self.leases = {}                       # mac -> (ip, expiry_time)

    def _free_ip(self, now):
        """Return an address that is unused or whose lease has expired."""
        in_use = {ip for ip, exp in self.leases.values() if exp > now}
        return next((ip for ip in self.pool if ip not in in_use), None)

    def discover(self, mac, now):
        """Step 1 -> 2: answer with an Offer, or None when the pool is empty."""
        if mac in self.leases and self.leases[mac][1] > now:
            return self.leases[mac][0]         # reuse the client's current address
        return self._free_ip(now)

    def request(self, mac, ip, now):
        """Step 3 -> 4: confirm the lease with an ACK (or NAK)."""
        if ip in {i for m, (i, e) in self.leases.items() if e > now and m != mac}:
            return "NAK"
        self.leases[mac] = (ip, now + self.lease_s)
        return "ACK"

    def release(self, mac):
        """Client gives the address back early."""
        self.leases.pop(mac, None)


def main():
    server = DhcpServer("192.168.1.100", "192.168.1.102")
    now = 0
    print("=== DORA for three clients (pool of 3 addresses) ===")
    for i in range(1, 5):
        mac = f"AA:BB:CC:00:00:{i:02d}"
        offer = server.discover(mac, now)
        if offer is None:
            print(f"{mac}: Discover -> no Offer (pool exhausted)")
            continue
        result = server.request(mac, offer, now)
        print(f"{mac}: Discover -> Offer {offer} -> Request -> {result}")

    lease = server.lease_s
    print(f"\nLease = {lease} s: renew (T1) at {lease * 0.5:.0f} s, rebind (T2) at {lease * 0.875:.0f} s")

    server.release("AA:BB:CC:00:00:02")
    mac4 = "AA:BB:CC:00:00:04"
    offer = server.discover(mac4, now)
    print(f"After a release, {mac4} is offered {offer} -> {server.request(mac4, offer, now)}")

    later = lease + 1
    print(f"\nAt t = {later} s every lease has expired; free address offered: {server.discover('AA:BB:CC:00:00:09', later)}")


if __name__ == "__main__":
    main()
```

## 5. Practice Questions

1. Why are Discover and Request both broadcast?
2. What happens if two DHCP servers answer the same Discover?
3. What does a client do if its lease expires and no server answers?

---

[← Day-19](../Day-19/README.md) | [Repository home](../README.md) | [Day-21 →](../Day-21/README.md)

## Revision Notes

- Revision 1: Re-read the theory section and tightened the wording.
- Revision 2: Fixed minor typos and improved heading consistency.
- Revision 3: Cross-checked formulas against the lecture slides.
- Revision 4: Re-read the theory section and tightened the wording.
- Revision 5: Re-read the theory section and tightened the wording.
- Revision 6: Improved readability of the protocol description.
