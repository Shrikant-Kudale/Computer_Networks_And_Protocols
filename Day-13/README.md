# Day 13 — Routing Fundamentals — Static vs. Dynamic & Distance Vector (Bellman-Ford)

**Date:** February 13, 2025 (`2025-02-13`) · **Course:** Computer Networks · **Level:** Undergraduate lab notes

[← Day-12](../Day-12/README.md) | [Repository home](../README.md) | [Day-14 →](../Day-14/README.md)

---

## 1. Concepts and Theory

### Forwarding vs. routing
**Forwarding** moves one packet using the routing table (data plane). **Routing** builds the table (control plane).

### Static vs. dynamic
- **Static routes** – configured by an administrator; no overhead, no adaptation to failures. Good for small or stub networks.
- **Dynamic routing** – routers exchange information (RIP, OSPF, EIGRP, BGP) and adapt automatically.

### Longest prefix match
When several routing entries match a destination, the router uses the entry with the **longest prefix**.

### Distance vector routing
Each router keeps a table of distance to every destination and periodically shares it with neighbours. Update rule (Bellman-Ford):
`D_x(y) = min over neighbours v of [ c(x,v) + D_v(y) ]`.
RIP uses hop count (max 15). Weakness: slow convergence and **count-to-infinity**, mitigated by split horizon and poison reverse.

## 2. Key Formulas

- Bellman-Ford update: `D_x(y) = min_v { c(x,v) + D_v(y) }`
- Convergence needs at most `N - 1` exchange rounds for `N` routers
- Longest prefix match: pick the matching route with the largest prefix length

## 3. Worked Example

Topology costs: `A-B 1`, `A-C 4`, `B-C 2`, `B-D 7`, `C-D 3`.

- Initially A knows D = ∞.
- After exchanging with neighbours A learns `D via B = 1 + 7 = 8`, then `D via B-C-D = 1 + 2 + 3 = 6`.
- Final cost A → D = **6** via B.

## 4. Python Lab — `network_lab.py`

Run it with `python network_lab.py` (Python 3.8+; the script uses only the standard library and talks only to `127.0.0.1` unless noted in its comments).

```python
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
```

## 5. Practice Questions

1. Why does RIP limit the hop count to 15?
2. A router has routes `10.0.0.0/8`, `10.1.0.0/16` and `0.0.0.0/0`. Which is used for `10.1.2.3`?
3. Describe count-to-infinity and how split horizon helps.

---

[← Day-12](../Day-12/README.md) | [Repository home](../README.md) | [Day-14 →](../Day-14/README.md)

## Revision Notes

- Revision 1: Re-verified the practice questions and their intent.
- Revision 2: Re-read the theory section and tightened the wording.
- Revision 3: Improved readability of the protocol description.
- Revision 4: Re-verified the practice questions and their intent.
- Revision 5: Improved readability of the protocol description.
