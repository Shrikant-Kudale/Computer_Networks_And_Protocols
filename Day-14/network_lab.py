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
