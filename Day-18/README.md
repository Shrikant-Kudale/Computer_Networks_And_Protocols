# Day 18 — Building a Multi-Client TCP Echo & Chat Server in Python (`socket` + `threading`)

**Date:** February 18, 2025 (`2025-02-18`) · **Course:** Computer Networks · **Level:** Undergraduate lab notes

[← Day-17](../Day-17/README.md) | [Repository home](../README.md) | [Day-19 →](../Day-19/README.md)

---

## 1. Concepts and Theory

### Client-server model
A **server** binds to a port and waits (`listen`, `accept`); **clients** connect (`connect`). Each accepted connection gives the server a *new* socket for that client.

### Server socket lifecycle
`socket()` → `bind()` → `listen()` → `accept()` → `recv()/send()` → `close()`.
Client: `socket()` → `connect()` → `send()/recv()` → `close()`.

### Serving many clients
A single blocking loop serves one client at a time. Options: **one thread per client** (this lab), `select`/`selectors`, or `asyncio`. With threads, shared data (the client list) must be protected with a **lock**.

### Echo vs. chat
An *echo* server returns exactly what it received. A *chat* server also **broadcasts** each message to every other connected client.

### TCP is a byte stream
`recv()` may return part of a message or several messages together. Real protocols add delimiters (such as `\n`) or length prefixes.

## 2. Key Formulas

- Max simultaneous connections are limited by file descriptors and memory, not by ports alone
- Backlog: `listen(n)` queues up to roughly `n` pending connections
- Latency of an echo round trip ≈ `RTT + server processing time`

## 3. Worked Example

Two clients A and B connect. A sends `hello`:
- A receives `echo: hello` from the server (echo).
- B receives `[port] hello` (broadcast).

Using `port 0` in `bind()` asks the OS for any free port, which avoids "address in use" errors in demos.

## 4. Python Lab — `network_lab.py`

Run it with `python network_lab.py` (Python 3.8+; the script uses only the standard library and talks only to `127.0.0.1` unless noted in its comments).

```python
"""Day-18: Multi-client TCP echo + chat server using socket and threading."""
import socket
import threading
import time

clients = []
lock = threading.Lock()                 # protects the shared client list


def broadcast(data, sender):
    """Send a message to every client except the one who wrote it."""
    with lock:
        for conn in clients:
            if conn is not sender:
                try:
                    conn.sendall(data)
                except OSError:
                    pass


def handle_client(conn, addr):
    """Echo to the sender, broadcast to the rest, clean up on disconnect."""
    with lock:
        clients.append(conn)
    try:
        while True:
            data = conn.recv(1024)
            if not data:                       # empty bytes = client closed
                break
            conn.sendall(b"echo: " + data)
            broadcast(f"[{addr[1]}] ".encode() + data, conn)
    except OSError:
        pass
    finally:
        with lock:
            clients.remove(conn)
        conn.close()


def serve(srv):
    """Accept connections forever, one thread per client."""
    while True:
        try:
            conn, addr = srv.accept()
        except OSError:                        # listening socket was closed
            break
        threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()


def read_reply(sock):
    try:
        return sock.recv(1024).decode()
    except socket.timeout:
        return "(nothing received)"


def main():
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.bind(("127.0.0.1", 0))
    srv.listen(5)
    threading.Thread(target=serve, args=(srv,), daemon=True).start()
    host, port = srv.getsockname()

    alice = socket.create_connection((host, port), timeout=2)
    bob = socket.create_connection((host, port), timeout=2)
    time.sleep(0.2)                            # let the server register both clients

    alice.sendall(b"hello everyone")
    print("Alice received:", read_reply(alice))
    print("Bob received  :", read_reply(bob))


    for sock in (alice, bob):
        sock.close()
    srv.close()


if __name__ == "__main__":
    main()
```

## 5. Practice Questions

1. Why does the server need a lock around the client list?
2. What would happen to other clients if the server handled each client without threads?
3. How could you add usernames to the chat protocol?

---

[← Day-17](../Day-17/README.md) | [Repository home](../README.md) | [Day-19 →](../Day-19/README.md)

## Revision Notes

- Revision 1: Re-verified the practice questions and their intent.
- Revision 2: Added a clarifying remark to the worked example.
- Revision 3: Polished the summary and revision checklist.
- Revision 4: Improved readability of the protocol description.
- Revision 5: Polished the summary and revision checklist.
- Revision 6: Cross-checked formulas against the lecture slides.
