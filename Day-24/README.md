# Day 24 — Email Protocols — SMTP, POP3 & IMAP Architecture (`smtplib` & `email`)

**Date:** February 24, 2025 (`2025-02-24`) · **Course:** Computer Networks · **Level:** Undergraduate lab notes

[← Day-23](../Day-23/README.md) | [Repository home](../README.md) | [Day-25 →](../Day-25/README.md)

---

## 1. Concepts and Theory

### Email architecture
**User Agent (MUA)** → **SMTP** → sender's **Mail Transfer Agent (MTA)** → **SMTP** → recipient's MTA → **mailbox** → **POP3 / IMAP / webmail** → recipient's MUA. DNS **MX records** tell MTAs where to deliver.

### SMTP (push protocol, TCP 25 / 587 / 465)
Text commands: `HELO/EHLO`, `MAIL FROM`, `RCPT TO`, `DATA` (ends with a line containing only `.`), `QUIT`. Reply codes: `220` ready, `250` OK, `354` start mail input, `221` closing, `550` mailbox unavailable.

### POP3 vs. IMAP (pull protocols)
| | POP3 (TCP 110/995) | IMAP (TCP 143/993) |
|---|---|---|
| Mail storage | Downloaded to client, usually deleted from server | Stays on the server |
| Multiple devices | Poor | Excellent |
| Folders / flags | No | Yes (read/unread, folders) |
| Offline use | Strong | Needs sync/cache |

### Message format
Headers (`From`, `To`, `Subject`, `Date`, `Message-ID`) + blank line + body. **MIME** adds attachments and non-ASCII text.

## 2. Key Formulas

- Base64 encoding grows data by about `4/3` (33 %)
- Email size limit ≈ `attachment size * 1.37` after MIME encoding
- SMTP session ≈ `~6 round trips` for one message

## 3. Worked Example

```
S: 220 lab.local ESMTP ready
C: EHLO client.local          S: 250 lab.local
C: MAIL FROM:<a@lab.local>    S: 250 OK
C: RCPT TO:<b@lab.local>      S: 250 OK
C: DATA                       S: 354 End data with <CR><LF>.<CR><LF>
C: (headers + body) .         S: 250 Message queued
C: QUIT                       S: 221 Bye
```

## 4. Python Lab — `network_lab.py`

Run it with `python network_lab.py` (Python 3.8+; the script uses only the standard library and talks only to `127.0.0.1` unless noted in its comments).

```python
"""Day-24: SMTP with smtplib + email against a tiny local SMTP server."""
import smtplib
import socket
import threading
from email.message import EmailMessage

received = []                               # messages captured by the toy server


def smtp_server(srv):
    """Speak just enough SMTP for one session: 220, 250, 354, 221."""
    conn, _ = srv.accept()
    f = conn.makefile("rwb")

    def say(text):
        f.write(text.encode() + b"\r\n")
        f.flush()

    say("220 lab.local ESMTP ready")
    lines = []
    while True:
        line = f.readline().decode().strip()
        cmd = line.upper()
        if cmd.startswith(("EHLO", "HELO", "MAIL FROM", "RCPT TO")):
            say("250 OK")
        elif cmd == "DATA":
            say("354 End data with <CR><LF>.<CR><LF>")
            while (row := f.readline().decode().rstrip("\r\n")) != ".":
                lines.append(row)
            say("250 Message queued")
        elif cmd == "QUIT":
            say("221 Bye")
            break
        elif not line:
            break
    received.append("\n".join(lines))
    conn.close()


def main():
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.bind(("127.0.0.1", 0))
    srv.listen(1)
    port = srv.getsockname()[1]
    thread = threading.Thread(target=smtp_server, args=(srv,))
    thread.start()

    msg = EmailMessage()                    # builds correct RFC 5322 headers
    msg["From"] = "student@lab.local"
    msg["To"] = "teacher@lab.local"
    msg["Subject"] = "Computer Networks - Day 24"
    msg.set_content("SMTP pushes mail; IMAP/POP3 pull it.")

    with smtplib.SMTP("127.0.0.1", port, local_hostname="client.local", timeout=5) as client:
        client.set_debuglevel(1)            # prints the SMTP conversation
        client.send_message(msg)

    thread.join(timeout=5)
    srv.close()
    print("\n=== Message as received by the server ===")
    print(received[0] if received else "(nothing received)")

    print("\n=== Retrieval protocols ===")
    print(f"{'Protocol':<8}{'Port':<10}{'Mail stays on server'}")
    for name, port, stays in (("POP3", "110/995", "No (usually)"), ("IMAP", "143/993", "Yes")):
        print(f"{name:<8}{port:<10}{stays}")


if __name__ == "__main__":
    main()
```

## 5. Practice Questions

1. Why is SMTP called a push protocol and IMAP a pull protocol?
2. Which protocol suits a user reading mail on a phone and a laptop? Why?
3. What role do MX records play in delivery?

---

[← Day-23](../Day-23/README.md) | [Repository home](../README.md) | [Day-25 →](../Day-25/README.md)

## Revision Notes

- Revision 1: Re-verified the practice questions and their intent.
- Revision 2: Improved readability of the protocol description.
- Revision 3: Fixed minor typos and improved heading consistency.
- Revision 4: Improved readability of the protocol description.
- Revision 5: Re-read the theory section and tightened the wording.
