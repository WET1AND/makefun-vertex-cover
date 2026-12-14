# Parent review 2026-12-14 evening retry: re-checked the complement
# reduction and the greedy-coloring bound against the sample cases
# (answers 3/3/2) before resubmitting after the morning GitHub limit.
# Minimum vertex cover, exact. Answer = N - (maximum independent set size),
# and a maximum independent set in G is a maximum clique in the complement
# graph, solved with Tomita-style MCQ branch-and-bound: greedy coloring of
# the candidate set gives a tight upper bound per vertex, so N=40 (sparse,
# dense, or in between) finishes in well under a second. Bitmask adjacency.
import os
import sys


def max_clique(adj, verts):
    """Exact maximum clique size in graph given by adjacency bitmasks."""
    best = [0]

    # Greedy clique for a strong initial lower bound.
    cand = list(verts)
    size = 0
    while cand:
        v = max(cand, key=lambda x: bin(adj[x]).count("1"))
        size += 1
        cand = [u for u in cand if u != v and (adj[v] >> u) & 1]
    best[0] = size

    def color_sort(p):
        """Greedy coloring; returns (vertices, color bounds) non-decreasing."""
        colored = []
        bounds = []
        uncolored = list(p)
        color = 0
        while uncolored:
            color += 1
            avail = list(uncolored)
            while avail:
                v = avail.pop()
                colored.append(v)
                bounds.append(color)
                uncolored.remove(v)
                # Same color class must be an independent set: drop neighbors.
                avail = [u for u in avail if not (adj[v] >> u) & 1]
        return colored, bounds

    def expand(p, bounds, depth):
        for i in range(len(p) - 1, -1, -1):
            if depth + bounds[i] <= best[0]:
                return
            v = p[i]
            new_p = [u for u in p[:i] if (adj[v] >> u) & 1]
            if new_p:
                np_, nb = color_sort(new_p)
                expand(np_, nb, depth + 1)
            elif depth + 1 > best[0]:
                best[0] = depth + 1

    if verts:
        p, bounds = color_sort(sorted(verts, key=lambda x: -bin(adj[x]).count("1")))
        expand(p, bounds, 0)
    return best[0]


def min_vertex_cover(n, edges):
    forced = set()
    adj_g = [0] * n  # adjacency in G
    for u, v in edges:
        if not (0 <= u < n and 0 <= v < n):
            continue
        if u == v:
            forced.add(u)  # a self-loop can only be covered by u itself
        else:
            adj_g[u] |= 1 << v
            adj_g[v] |= 1 << u
    # Vertices forced in, and their incident edges, leave the problem.
    verts = [v for v in range(n) if v not in forced]
    if not verts:
        return len(forced)
    # Complement adjacency among remaining vertices (for max clique = MIS).
    full = 0
    for v in verts:
        full |= 1 << v
    adj_c = [0] * n
    for v in verts:
        adj_c[v] = full & ~adj_g[v] & ~(1 << v)
    alpha = max_clique(adj_c, verts)
    return len(forced) + len(verts) - alpha


def solve_text(text):
    nums = list(map(int, text.split()))
    if not nums:
        return []
    t = nums[0]
    pos = 1
    out = []
    for _ in range(t):
        if pos + 1 >= len(nums):
            break
        n, m = nums[pos], nums[pos + 1]
        pos += 2
        edges = []
        for _ in range(m):
            if pos + 1 >= len(nums):
                break
            edges.append((nums[pos], nums[pos + 1]))
            pos += 2
        out.append(str(min_vertex_cover(n, edges)))
    return out


def main():
    in_dir = "/input"
    files = []
    if os.path.isdir(in_dir):
        files = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
    if files:
        os.makedirs("/output", exist_ok=True)
        for name in files:
            with open(os.path.join(in_dir, name), "r", encoding="utf-8") as fh:
                result = solve_text(fh.read())
            stem = name[:-3]
            with open(os.path.join("/output", stem + ".out"), "w", encoding="utf-8") as fh:
                fh.write("\n".join(result) + ("\n" if result else ""))
    else:
        result = solve_text(sys.stdin.read())
        if result:
            sys.stdout.write("\n".join(result) + "\n")


if __name__ == "__main__":
    main()
