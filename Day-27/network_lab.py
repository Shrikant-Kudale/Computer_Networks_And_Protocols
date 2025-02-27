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
