# Day 27 — Wireless Networks (IEEE 802.11), WPA2/WPA3 & Mobile IP Overview

**Date:** February 27, 2025 (`2025-02-27`) · **Course:** Computer Networks · **Level:** Undergraduate lab notes

[← Day-26](../Day-26/README.md) | [Repository home](../README.md) | [Day-28 →](../Day-28/README.md)

---

## 1. Concepts and Theory

### IEEE 802.11 (Wi-Fi)
Wireless LAN standard using **CSMA/CA**. Components: **stations**, **access point (AP)**, **SSID**, **BSS/ESS**. Bands: 2.4 GHz (long range, crowded; non-overlapping channels 1, 6, 11), 5 GHz and 6 GHz (faster, shorter range).

| Standard | Name | Band | Max rate (theoretical) |
|---|---|---|---|
| 802.11b | – | 2.4 GHz | 11 Mbps |
| 802.11g | – | 2.4 GHz | 54 Mbps |
| 802.11n | Wi-Fi 4 | 2.4/5 GHz | 600 Mbps |
| 802.11ac | Wi-Fi 5 | 5 GHz | ~6.9 Gbps |
| 802.11ax | Wi-Fi 6/6E | 2.4/5/6 GHz | ~9.6 Gbps |

### Wi-Fi security
- **WEP** – broken. **WPA2** – AES-CCMP; WPA2-Personal derives the key from the passphrase with **PBKDF2** (4096 iterations of HMAC-SHA1 using the SSID as salt), then a 4-way handshake creates session keys. **WPA3** – SAE (Dragonfly) replaces the PSK exchange, resisting offline dictionary attacks, and adds forward secrecy.

### Mobile IP
Lets a host keep its **home address** while moving. The **home agent** intercepts packets and **tunnels** them to the host's **care-of address** in the visited network (via a **foreign agent** or co-located address).

## 2. Key Formulas

- Free-space path loss: `FSPL(dB) = 20 log10(d_km) + 20 log10(f_MHz) + 32.44`
- 2.4 GHz channel centre: `f = 2407 + 5 * channel` MHz (channels 1-13)
- WPA2 PMK: `PBKDF2(HMAC-SHA1, passphrase, SSID, 4096, 256 bits)`

## 3. Worked Example

Path loss at 2.4 GHz over 0.1 km: `20 log10(0.1) + 20 log10(2400) + 32.44 = -20 + 67.60 + 32.44 ≈ 80.0 dB`.

At 5 GHz the same distance loses about `6.4 dB` more (`20 log10(5000/2400)`).

Channels 1, 6, 11 are centred at 2412, 2437 and 2462 MHz – 25 MHz apart, so they do not overlap.

## 4. Python Lab — `network_lab.py`

Run it with `python network_lab.py` (Python 3.8+; the script uses only the standard library and talks only to `127.0.0.1` unless noted in its comments).

```python
"""Day-27: Wi-Fi maths (FSPL, channels), WPA2 PMK derivation and a Mobile IP tunnel."""
import hashlib
import math


def fspl_db(distance_km, freq_mhz):
    """Free-space path loss in decibels."""
    return 20 * math.log10(distance_km) + 20 * math.log10(freq_mhz) + 32.44


def channel_freq_mhz(channel):
    """Centre frequency of a 2.4 GHz channel (1-13)."""
    return 2407 + 5 * channel


def overlap(ch_a, ch_b, width_mhz=22):
    """Two 2.4 GHz channels overlap when their centres are closer than the width."""
    return abs(channel_freq_mhz(ch_a) - channel_freq_mhz(ch_b)) < width_mhz


def wpa2_pmk(passphrase, ssid):
    """WPA2-Personal Pairwise Master Key: PBKDF2-HMAC-SHA1, 4096 rounds, 32 bytes."""
    return hashlib.pbkdf2_hmac("sha1", passphrase.encode(), ssid.encode(), 4096, 32)


class HomeAgent:
    """Mobile IP: tunnel packets for the home address to the care-of address."""

    def __init__(self):
        self.bindings = {}

    def register(self, home_addr, care_of):
        self.bindings[home_addr] = care_of

    def forward(self, packet_dst):
        care_of = self.bindings.get(packet_dst)
        if care_of is None:
            return f"deliver {packet_dst} on the home network"
        return f"encapsulate (IP-in-IP) and tunnel to care-of address {care_of}"


def main():
    print("=== Free-space path loss ===")
    for dist, freq in ((0.1, 2437), (0.1, 5180), (1.0, 2437)):
        print(f"  d={dist:>4} km, f={freq} MHz -> {fspl_db(dist, freq):6.1f} dB")

    print("\n=== 2.4 GHz channels ===")
    for ch in (1, 6, 11):
        print(f"  channel {ch:>2}: {channel_freq_mhz(ch)} MHz")
    print("  1 vs 6 overlap :", overlap(1, 6))
    print("  1 vs 3 overlap :", overlap(1, 3))

    pmk = wpa2_pmk("correct horse battery", "LabNetwork")
    print("\nWPA2 PMK (hex):", pmk.hex())
    print("PMK length    :", len(pmk), "bytes = 256 bits")

    agent = HomeAgent()
    print("\n=== Mobile IP ===")
    print("  before moving:", agent.forward("10.1.1.50"))
    agent.register("10.1.1.50", "172.16.9.4")
    print("  after moving :", agent.forward("10.1.1.50"))


if __name__ == "__main__":
    main()
```

## 5. Practice Questions

1. Why are channels 1, 6 and 11 recommended on 2.4 GHz?
2. Why does WPA3-SAE resist offline dictionary attacks better than WPA2-PSK?
3. In Mobile IP, which agent forwards packets to the mobile node and how?

---

[← Day-26](../Day-26/README.md) | [Repository home](../README.md) | [Day-28 →](../Day-28/README.md)

## Revision Notes

- Revision 1: Polished the summary and revision checklist.
- Revision 2: Re-verified the practice questions and their intent.
- Revision 3: Reviewed code comments for clarity.
- Revision 4: Polished the summary and revision checklist.
- Revision 5: Re-read the theory section and tightened the wording.
