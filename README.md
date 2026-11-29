<h1 align="center">📡 Computer-Networks-Protocols-Lab-Notes</h1>

<p align="center"><strong>A 28-Day Hands-On Computer Networks & Protocol Engineering Study Notebook</strong></p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.14-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/TCP%2FIP-Stack-00599C?style=for-the-badge&logo=cisco&logoColor=white" alt="TCP/IP" />
  <img src="https://img.shields.io/badge/Sockets-Networking-2EA44F?style=for-the-badge&logo=wireshark&logoColor=white" alt="Sockets" />
  <img src="https://img.shields.io/badge/TLS%2FSSL-Security-D93025?style=for-the-badge&logo=letsencrypt&logoColor=white" alt="Security" />
</p>

---

## 🛠️ Key Skills & Competencies Learned

* **Network Architecture & OSI/TCP-IP Models:** Analyzing layered network architectures, topologies, switching mechanisms, and physical transmission limits (Shannon capacity, bandwidth, and latency).
* **Data Link & Error Control:** Implementing framing, byte/bit stuffing, CRC checksums (`zlib.crc32`), sliding window protocols (Stop-and-Wait, Go-Back-N, Selective Repeat), and MAC protocols (CSMA/CD, CSMA/CA).
* **IP Addressing, Subnetting & Routing:** Crafting IPv4 packet headers (`struct`), calculating CIDR, VLSM, and supernets (`ipaddress`), transitioning to IPv6, and simulating routing algorithms (Bellman-Ford, Dijkstra/OSPF, BGP).
* **Transport Layer & Concurrent Socket Programming:** Developing UDP datagram clients/servers and multi-threaded TCP chat/echo servers (`socket`, `threading`), alongside TCP congestion control (Slow Start, AIMD).
* **Application Protocols & Network Security:** Inspecting DNS resolution, HTTP/1.1 vs. HTTP/2 servers (`http.server`), REST/JSON clients (`urllib.request`), SMTP/IMAP flows (`smtplib`), firewalls/ACLs, and TLS/SSL handshakes (`ssl`).

---

## 💡 Core Idea & Repository Overview

This repository is a structured, 28-day undergraduate Computer Networks lab notebook designed to bridge theoretical networking formulas with executable Python implementations. Each daily module pairs protocol fundamentals, mathematical derivations, and practice problems with a standalone, standard-library-only Python simulation (`127.0.0.1`)—eliminating third-party dependencies to reveal how protocols operate under the hood.

### Protocol Progression Architecture

```mermaid
graph LR
    A[Days 1-7: Physical & Data Link] --> B[Days 8-14: Network & Routing]
    B --> C[Days 15-18: Transport & Sockets]
    C --> D[Days 19-24: Network Services & App Layer]
    D --> E[Days 25-28: Security, Wireless & Capstone]
    
    style A fill:#1e293b,stroke:#38bdf8,stroke-width:2px,color:#fff
    style B fill:#1e293b,stroke:#818cf8,stroke-width:2px,color:#fff
    style C fill:#1e293b,stroke:#34d399,stroke-width:2px,color:#fff
    style D fill:#1e293b,stroke:#fbbf24,stroke-width:2px,color:#fff
    style E fill:#1e293b,stroke:#f87171,stroke-width:2px,color:#fff