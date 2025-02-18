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
