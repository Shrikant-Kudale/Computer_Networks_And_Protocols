# Computer-Networks-Protocols-Lab-Notes

A 28-day, undergraduate-level Computer Networks lab notebook covering **February 1 - February 28, 2025**.
Each day pairs protocol theory and formulas with a short, commented Python demo built on the standard library
(`socket`, `ipaddress`, `urllib.request`, `http.server`, `struct`, `zlib`, `ssl`, `smtplib`).

## Repository layout

```
Computer-Networks-Protocols-Lab-Notes/
├── README.md                    <- this file
├── repo_metadata.json           <- date range and topic list
├── backdate_commit_pipeline.py  <- interactive backdated git commit pipeline
├── Day-01/ ... Day-28/
│   ├── README.md                <- theory, formulas, worked example, code, practice questions
│   ├── network_lab.py           <- 35-80 line commented Python demo
│   └── metadata.json            <- day, date, topic, 5 commit messages
```

## Curriculum

| Day | Date | Topic |
|---|---|---|
| [Day-01](Day-01/) | 2025-02-01 | Network Topologies, LAN/MAN/WAN & Packet vs. Circuit Switching |
| [Day-02](Day-02/) | 2025-02-02 | The 7-Layer OSI Reference Model vs. 4-Layer TCP/IP Stack |
| [Day-03](Day-03/) | 2025-02-03 | Physical Layer — Transmission Media, Bandwidth, Latency & Shannon Capacity |
| [Day-04](Day-04/) | 2025-02-04 | Data Link Layer — Framing, Byte/Bit Stuffing & MAC Addressing |
| [Day-05](Day-05/) | 2025-02-05 | Error Detection & Correction — Parity, Checksum & CRC (`zlib.crc32`) |
| [Day-06](Day-06/) | 2025-02-06 | Flow & Error Control — Stop-and-Wait, Go-Back-N & Selective Repeat |
| [Day-07](Day-07/) | 2025-02-07 | Medium Access Control — ALOHA, CSMA/CD (Ethernet) & CSMA/CA (Wi-Fi) |
| [Day-08](Day-08/) | 2025-02-08 | Network Layer — IPv4 Header Structure & Packet Fragmentation (`struct`) |
| [Day-09](Day-09/) | 2025-02-09 | IPv4 Addressing, Classful vs. Classless (CIDR) & Subnetting (`ipaddress`) |
| [Day-10](Day-10/) | 2025-02-10 | Variable Length Subnet Masking (VLSM) & Supernetting Worked Examples |
| [Day-11](Day-11/) | 2025-02-11 | Address Resolution Protocol (ARP), ICMP Ping & Traceroute Mechanics |
| [Day-12](Day-12/) | 2025-02-12 | IPv6 Addressing, Header Simplification & Dual-Stack Transition |
| [Day-13](Day-13/) | 2025-02-13 | Routing Fundamentals — Static vs. Dynamic & Distance Vector (Bellman-Ford) |
| [Day-14](Day-14/) | 2025-02-14 | Link-State Routing (Dijkstra / OSPF) & Path-Vector (BGP Overview) |
| [Day-15](Day-15/) | 2025-02-15 | Transport Layer — Ports, Multiplexing & UDP Datagram Sockets (`socket`) |
| [Day-16](Day-16/) | 2025-02-16 | TCP Segment Structure, 3-Way Handshake & Connection Teardown |
| [Day-17](Day-17/) | 2025-02-17 | TCP Flow Control (Sliding Window) & Congestion Control (Slow Start, AIMD) |
| [Day-18](Day-18/) | 2025-02-18 | Building a Multi-Client TCP Echo & Chat Server in Python (`socket` + `threading`) |
| [Day-19](Day-19/) | 2025-02-19 | Network Address Translation (NAT), PAT & Port Forwarding |
| [Day-20](Day-20/) | 2025-02-20 | DHCP DORA Process & Dynamic IP Lease Management |
| [Day-21](Day-21/) | 2025-02-21 | Domain Name System (DNS) Hierarchy, Record Types & Resolution (`socket.gethostbyname_ex`) |
| [Day-22](Day-22/) | 2025-02-22 | HTTP/1.1 vs. HTTP/2 — Request/Response Methods, Headers & Status Codes (`http.server`) |
| [Day-23](Day-23/) | 2025-02-23 | REST API Client Basics & JSON Over HTTP (`urllib.request` & `json`) |
| [Day-24](Day-24/) | 2025-02-24 | Email Protocols — SMTP, POP3 & IMAP Architecture (`smtplib` & `email`) |
| [Day-25](Day-25/) | 2025-02-25 | Network Security Basics — Firewalls, ACLs & Packet Filtering Concepts |
| [Day-26](Day-26/) | 2025-02-26 | TLS/SSL Handshake, Digital Certificates & HTTPS Inspection (`ssl` module) |
| [Day-27](Day-27/) | 2025-02-27 | Wireless Networks (IEEE 802.11), WPA2/WPA3 & Mobile IP Overview |
| [Day-28](Day-28/) | 2025-02-28 | Capstone — Local Port Scanner, Subnet Calculator & HTTP Health Monitor |

## How to use the notes

1. Read a day's `README.md` (theory, formulas, worked example).
2. Study `network_lab.py`, then run it: `cd Day-05 && python network_lab.py`.
3. Attempt the practice questions before looking at the formulas again.

Demos that need a server start one on `127.0.0.1` with an OS-chosen port. Day 21 and Day 26 also try a real
lookup/connection and print a friendly message if you are offline.

## Creating the commit history

`backdate_commit_pipeline.py` is interactive. From the repository root:

```bash
python backdate_commit_pipeline.py
```

It will:

1. Remove a stale `.git/index.lock`, run `git init` and `git branch -M main` if needed, and make sure `user.name` / `user.email` exist.
2. Ask for the (empty) GitHub repository URL, the minimum commits per day (default 2) and the maximum (default 5).
3. Walk through Day-01 to Day-28, creating commits dated 2025-02-01 to 2025-02-28 with sorted daytime timestamps (`+05:30`).
4. Print a summary table and ask `Push all commits to origin main now? [y/N]`.

Note: commit dates are set by the script, so the history will show the notes as written on those days.
Only the Python standard library and `git` are required.

## Safety note

All network demos run against `127.0.0.1`. The Day-28 port scanner must only be pointed at machines and networks you own or are authorised to test.
