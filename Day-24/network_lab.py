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
