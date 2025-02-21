"""Day-21: DNS hierarchy simulation, query packet encoding and real lookups."""
import socket
import struct

# A toy hierarchy: root -> TLD -> authoritative server records
ROOT = {"com": "tld-com-server"}
TLD = {"tld-com-server": {"example.com": "ns1.example.com"}}
AUTH = {"ns1.example.com": {"www.example.com": {"A": "93.184.216.34"},
                            "example.com": {"MX": "mail.example.com", "NS": "ns1.example.com"}}}


def iterative_resolve(name, rtype="A"):
    """Walk root -> TLD -> authoritative, printing every referral."""
    tld = name.rsplit(".", 1)[-1]
    tld_server = ROOT[tld]
    print(f"  root says: ask {tld_server}")
    domain = ".".join(name.split(".")[-2:])
    auth_server = TLD[tld_server][domain]
    print(f"  {tld_server} says: ask {auth_server}")
    answer = AUTH[auth_server][name][rtype]
    print(f"  {auth_server} answers: {name} {rtype} {answer}")
    return answer


def encode_name(name):
    """example.com -> b'\\x07example\\x03com\\x00'."""
    parts = name.split(".")
    return b"".join(bytes([len(p)]) + p.encode() for p in parts) + b"\x00"


def build_query(name, qtype=1, ident=0x1234):
    """Build a standard DNS query (recursion desired) for an A record."""
    header = struct.pack("!HHHHHH", ident, 0x0100, 1, 0, 0, 0)
    return header + encode_name(name) + struct.pack("!HH", qtype, 1)


def main():
    print("=== Iterative resolution of www.example.com ===")
    iterative_resolve("www.example.com")
    print("\n=== Other records ===")
    iterative_resolve("example.com", "MX")

    query = build_query("example.com")
    print(f"\nDNS query is {len(query)} bytes:\n  {query.hex(' ')}")

    print("\n=== Real resolver lookups ===")
    for host in ("localhost", "example.com"):
        try:
            canonical, aliases, addresses = socket.gethostbyname_ex(host)
            print(f"  {host}: canonical={canonical} aliases={aliases} addresses={addresses}")
        except socket.gaierror as exc:
            print(f"  {host}: lookup failed ({exc}) - are you offline?")

    try:
        print("  reverse of 127.0.0.1 ->", socket.gethostbyaddr("127.0.0.1")[0])
    except (socket.herror, socket.gaierror) as exc:
        print("  reverse lookup failed:", exc)


if __name__ == "__main__":
    main()
