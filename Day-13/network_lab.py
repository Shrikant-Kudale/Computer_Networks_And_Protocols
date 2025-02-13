"""Day-13: Static routing with longest-prefix match and distance-vector (Bellman-Ford)."""
import ipaddress

INF = float("inf")


def longest_prefix_match(table, destination):
    """Return the (network, next_hop) with the longest matching prefix."""
    dest = ipaddress.ip_address(destination)
    matches = [(ipaddress.ip_network(net), hop) for net, hop in table.items()
               if dest in ipaddress.ip_network(net)]
    return max(matches, key=lambda m: m[0].prefixlen) if matches else None


def distance_vector(links):
    """Iterate neighbour exchanges until no router's table changes."""
    nodes = sorted({n for pair in links for n in pair})
    cost = {}
    for (a, b), c in links.items():          # links are bidirectional
        cost[(a, b)] = cost[(b, a)] = c
    dist = {n: {m: (0 if n == m else INF) for m in nodes} for n in nodes}
    rounds, changed = 0, True
    while changed:
        changed = False
        rounds += 1
        for x in nodes:
            for v in nodes:
                if (x, v) not in cost:
                    continue                  # v is not a direct neighbour
                for y in nodes:
                    new = cost[(x, v)] + dist[v][y]
                    if new < dist[x][y]:
                        dist[x][y] = new
                        changed = True
    return dist, rounds


def main():
    table = {"10.0.0.0/8": "R1", "10.1.0.0/16": "R2", "10.1.2.0/24": "R3", "0.0.0.0/0": "ISP"}
    print("=== Longest prefix match ===")
    for dest in ("10.1.2.3", "10.1.9.9", "10.200.0.1", "8.8.8.8"):
        net, hop = longest_prefix_match(table, dest)
        print(f"{dest:<11} -> {str(net):<12} via {hop}")

    links = {("A", "B"): 1, ("A", "C"): 4, ("B", "C"): 2, ("B", "D"): 7, ("C", "D"): 3}
    dist, rounds = distance_vector(links)
    print(f"\n=== Distance vector converged after {rounds} rounds ===")
    nodes = sorted(dist)
    print("     " + "".join(f"{n:>4}" for n in nodes))
    for x in nodes:
        print(f"{x:>4} " + "".join(f"{dist[x][y]:>4}" for y in nodes))


if __name__ == "__main__":
    main()
