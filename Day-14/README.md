# Day 14 — Link-State Routing (Dijkstra / OSPF) & Path-Vector (BGP Overview)

**Date:** February 14, 2025 (`2025-02-14`) · **Course:** Computer Networks · **Level:** Undergraduate lab notes

[← Day-13](../Day-13/README.md) | [Repository home](../README.md) | [Day-15 →](../Day-15/README.md)

---

## 1. Concepts and Theory

### Link-state routing
Every router floods **link-state advertisements (LSAs)** describing its directly connected links. Each router builds the same **link-state database** (a complete map) and runs **Dijkstra's shortest path first (SPF)** algorithm to compute its own routing table.

### OSPF
Link-state interior gateway protocol. Uses cost (based on bandwidth), **areas** (area 0 is the backbone) to limit flooding, hello packets for neighbours, and **DR/BDR** election on broadcast networks. Fast convergence, no count-to-infinity.

### Path-vector and BGP
**BGP** is the Internet's inter-domain protocol between **Autonomous Systems (AS)**. Each route carries an **AS_PATH** list. Routers reject routes whose AS_PATH contains their own AS number (loop prevention). Selection prefers highest local preference, then shortest AS_PATH, among other tie-breakers. BGP is policy-driven rather than purely shortest-path.

## 2. Key Formulas

- Dijkstra: `d[v] = min(d[v], d[u] + w(u,v))` for the unvisited node `u` with smallest `d[u]`
- Complexity with a heap: `O((V + E) log V)`
- OSPF cost (reference bandwidth 100 Mbps): `cost = 100 Mbps / link bandwidth`
- BGP loop check: reject if `my_AS in AS_PATH`

## 3. Worked Example

Graph: `A-B 2`, `A-C 5`, `B-C 1`, `B-D 4`, `C-D 1`, `D-E 3`. Dijkstra from A:

- A=0 → B=2 → C=3 (via B) → D=4 (via C) → E=7
- Path A → E: `A-B-C-D-E` with cost 7.

BGP: paths `[65010, 65020, 65030]` vs. `[65040, 65030]` → choose the shorter AS_PATH (2 vs 3 ASes).

## 4. Python Lab — `network_lab.py`

Run it with `python network_lab.py` (Python 3.8+; the script uses only the standard library and talks only to `127.0.0.1` unless noted in its comments).

```python
"""Day-14: Dijkstra's shortest path (link-state/OSPF) and BGP AS-path selection."""
import heapq


def dijkstra(graph, source):
    """Return (distance, predecessor) dictionaries from the source router."""
    dist = {node: float("inf") for node in graph}
    prev = {node: None for node in graph}
    dist[source] = 0
    heap = [(0, source)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue                          # stale heap entry
        for v, w in graph[u].items():
            if d + w < dist[v]:
                dist[v] = d + w
                prev[v] = u
                heapq.heappush(heap, (dist[v], v))
    return dist, prev


def path_to(prev, target):
    """Rebuild the router path using the predecessor map."""
    path = []
    while target is not None:
        path.append(target)
        target = prev[target]
    return path[::-1]


def build_graph(edges):
    """Create an undirected adjacency dictionary from (a, b, cost) tuples."""
    graph = {}
    for a, b, w in edges:
        graph.setdefault(a, {})[b] = w
        graph.setdefault(b, {})[a] = w
    return graph


def bgp_best(routes, my_as):
    """Drop looped routes, prefer higher local-pref, then the shorter AS_PATH."""
    usable = [r for r in routes if my_as not in r["as_path"]]
    if not usable:
        return None
    return min(usable, key=lambda r: (-r["local_pref"], len(r["as_path"])))


def main():
    edges = [("A", "B", 2), ("A", "C", 5), ("B", "C", 1), ("B", "D", 4), ("C", "D", 1), ("D", "E", 3)]
    dist, prev = dijkstra(build_graph(edges), "A")
    print("=== Dijkstra from router A ===")
    for node in sorted(dist):
        print(f"  to {node}: cost {dist[node]:<2} path {' -> '.join(path_to(prev, node))}")

    print("\n=== OSPF cost (reference 100 Mbps) ===")
    for mbps in (10, 100, 1000):
        print(f"  {mbps:>4} Mbps -> cost {max(1, 100 // mbps)}")

    routes = [
        {"prefix": "198.51.100.0/24", "as_path": [65010, 65020, 65030], "local_pref": 100},
        {"prefix": "198.51.100.0/24", "as_path": [65040, 65030], "local_pref": 100},
        {"prefix": "198.51.100.0/24", "as_path": [65050, 65001, 65030], "local_pref": 100},
    ]
    best = bgp_best(routes, my_as=65001)
    print("\n=== BGP best path (my AS = 65001) ===")
    print("  chosen AS_PATH:", best["as_path"], "(the 65050 route was dropped: loop)")


if __name__ == "__main__":
    main()
```

## 5. Practice Questions

1. Why does OSPF use areas?
2. Compute the OSPF cost of a 10 Mbps link with reference bandwidth 100 Mbps.
3. Why can BGP not rely on the shortest AS_PATH alone?

---

[← Day-13](../Day-13/README.md) | [Repository home](../README.md) | [Day-15 →](../Day-15/README.md)

## Revision Notes

- Revision 1: Polished the summary and revision checklist.
- Revision 2: Cross-checked formulas against the lecture slides.
- Revision 3: Cross-checked formulas against the lecture slides.
- Revision 4: Polished the summary and revision checklist.
- Revision 5: Reviewed code comments for clarity.
- Revision 6: Fixed minor typos and improved heading consistency.
- Revision 7: Added a clarifying remark to the worked example.
