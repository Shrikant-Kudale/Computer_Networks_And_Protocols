"""Day-26: Inspect a TLS connection and certificate with the ssl module."""
import socket
import ssl
import time


def describe_context():
    """Show the secure defaults of a client-side TLS context."""
    ctx = ssl.create_default_context()
    print("OpenSSL version   :", ssl.OPENSSL_VERSION)
    print("Minimum TLS       :", ctx.minimum_version.name)
    print("Verify mode       :", ctx.verify_mode.name)
    print("Check hostname    :", ctx.check_hostname)
    return ctx


def name_of(rdn_sequence):
    """Flatten the certificate's nested subject/issuer tuples into a dict."""
    return {key: value for rdn in rdn_sequence for key, value in rdn}


def inspect_host(ctx, host, port=443, timeout=5):
    """Open a TLS connection and print the negotiated details."""
    with socket.create_connection((host, port), timeout=timeout) as raw:
        with ctx.wrap_socket(raw, server_hostname=host) as tls:   # handshake happens here
            cert = tls.getpeercert()
            cipher_name, _, bits = tls.cipher()
            expires = ssl.cert_time_to_seconds(cert["notAfter"])
            days_left = (expires - time.time()) / 86400
            print(f"\nConnected to      : {host}:{port}")
            print("Protocol version  :", tls.version())
            print("Cipher suite      :", cipher_name, f"({bits}-bit)")
            print("Subject           :", name_of(cert["subject"]).get("commonName"))
            print("Issuer            :", name_of(cert["issuer"]).get("organizationName"))
            print("Valid until       :", cert["notAfter"], f"({days_left:.0f} days left)")
            sans = [value for kind, value in cert.get("subjectAltName", ()) if kind == "DNS"]
            print("Alt names (first 5):", sans[:5])


def main():
    ctx = describe_context()
    print("\nHandshake steps: ClientHello -> ServerHello + Certificate -> key exchange -> Finished")
    try:
        inspect_host(ctx, "example.com")
    except (OSError, ssl.SSLError) as exc:
        print("\nCould not complete a live TLS connection (offline or blocked):", exc)
        print("The context settings above still show the secure client defaults.")


if __name__ == "__main__":
    main()
