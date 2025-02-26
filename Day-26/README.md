# Day 26 — TLS/SSL Handshake, Digital Certificates & HTTPS Inspection (`ssl` module)

**Date:** February 26, 2025 (`2025-02-26`) · **Course:** Computer Networks · **Level:** Undergraduate lab notes

[← Day-25](../Day-25/README.md) | [Repository home](../README.md) | [Day-27 →](../Day-27/README.md)

---

## 1. Concepts and Theory

### What TLS provides
**Encryption** (confidentiality), **integrity** (MAC/AEAD) and **server authentication** (certificates) on top of TCP. HTTPS = HTTP over TLS (port 443). SSL is obsolete; use TLS 1.2 or 1.3.

### TLS 1.2 handshake (simplified)
1. **ClientHello** – supported versions, cipher suites, random.
2. **ServerHello** + **Certificate** – chosen cipher suite, server certificate chain.
3. Key exchange (ECDHE) – both sides derive a shared secret; the server proves identity by signing.
4. **Finished** messages – verify the handshake; encrypted application data follows.
TLS 1.3 shortens this to **one round trip** and removes weak algorithms.

### Digital certificates (X.509)
Bind a public key to a domain name. Contents: subject, issuer (CA), validity period, public key, signature. The client validates the **chain** up to a trusted **root CA**, checks the **hostname** and the **expiry**.

### Cryptography roles
Asymmetric crypto (RSA/ECDSA) authenticates and exchanges keys; **symmetric** crypto (AES-GCM, ChaCha20) encrypts bulk data because it is much faster.

## 2. Key Formulas

- Days until expiry = `(notAfter - now) / 86400`
- TLS 1.2 full handshake ≈ `2 RTT` (plus TCP's 1 RTT); TLS 1.3 ≈ `1 RTT`
- AES-GCM key sizes: 128 or 256 bits

## 3. Worked Example

Visiting `https://example.com`:
- TCP handshake (1 RTT) → TLS 1.3 handshake (1 RTT) → first HTTP request.
- Client checks the certificate: hostname matches `example.com`, issuer chains to a trusted root, `notAfter` is in the future.
- Negotiated example: `TLSv1.3`, cipher `TLS_AES_256_GCM_SHA384`.

## 4. Python Lab — `network_lab.py`

Run it with `python network_lab.py` (Python 3.8+; the script uses only the standard library and talks only to `127.0.0.1` unless noted in its comments).

```python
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
```

## 5. Practice Questions

1. Why is bulk data encrypted with symmetric keys instead of RSA?
2. What checks does a browser perform on a server certificate?
3. Why does TLS 1.3 reduce connection setup latency?

---

[← Day-25](../Day-25/README.md) | [Repository home](../README.md) | [Day-27 →](../Day-27/README.md)

## Revision Notes

- Revision 1: Reviewed code comments for clarity.
- Revision 2: Improved readability of the protocol description.
- Revision 3: Re-verified the practice questions and their intent.
- Revision 4: Re-read the theory section and tightened the wording.
- Revision 5: Re-verified the practice questions and their intent.
- Revision 6: Improved readability of the protocol description.
- Revision 7: Improved readability of the protocol description.
