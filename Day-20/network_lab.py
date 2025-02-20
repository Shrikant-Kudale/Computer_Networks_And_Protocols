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
