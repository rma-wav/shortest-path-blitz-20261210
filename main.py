#!/usr/bin/env python3
"""Shortest Path Blitz: single-source shortest path solver.

Reads one case from /input/<id>.in and writes one answer per query to
/output/<id>.out. Exact integer arithmetic throughout (path totals can
pass 2**53), directed edges, parallel edges and zero weights all handled.

Strategy: one Dijkstra (binary heap, heapq) per distinct query source,
stopping as soon as every target asked from that source is settled.
Distances live in one reusable list, reset only over the nodes a search
actually touched, so sources with a small reach cost almost nothing.
"""

import heapq
import os
import sys

INF = 1 << 62  # far above any reachable total (<= ~2.5e16 here)


def solve(in_path, out_path):
    with open(in_path, "rb") as f:
        nums = list(map(int, f.read().split()))
    n = nums[0]
    m = nums[1]
    q = nums[2]

    # Compressed sparse row adjacency: flat neighbour/weight arrays, which
    # keep the Dijkstra inner loop on plain integer lists (measurably
    # faster than a list of per-node edge tuples).
    deg = [0] * n
    i = 3
    for _ in range(m):
        deg[nums[i]] += 1
        i += 3
    head = [0] * (n + 1)
    for u in range(n):
        head[u + 1] = head[u] + deg[u]
    to_arr = [0] * m
    w_arr = [0] * m
    pos = head[:n]
    i = 3
    for _ in range(m):
        u = nums[i]
        p = pos[u]
        pos[u] = p + 1
        to_arr[p] = nums[i + 1]
        w_arr[p] = nums[i + 2]
        i += 3

    # Group queries by source so each source is searched once.
    by_src = {}
    for qi in range(q):
        s = nums[i]
        t = nums[i + 1]
        i += 2
        lst = by_src.get(s)
        if lst is None:
            by_src[s] = [(t, qi)]
        else:
            lst.append((t, qi))

    ans = [-1] * q
    dist = [INF] * n
    heappush = heapq.heappush
    heappop = heapq.heappop

    for s, qlist in by_src.items():
        # Targets still unanswered for this source, with their query rows.
        pending = {}
        for t, qi in qlist:
            rows = pending.get(t)
            if rows is None:
                pending[t] = [qi]
            else:
                rows.append(qi)
        remaining = len(pending)

        dist[s] = 0
        touched = [s]
        heap = [(0, s)]
        while heap and remaining:
            du, u = heappop(heap)
            if du != dist[u]:
                continue  # stale heap entry
            rows = pending.pop(u, None)
            if rows is not None:
                for qi in rows:
                    ans[qi] = du
                remaining -= 1
                if remaining == 0:
                    break
            for ei in range(head[u], head[u + 1]):
                v = to_arr[ei]
                nd = du + w_arr[ei]
                if nd < dist[v]:
                    if dist[v] == INF:
                        touched.append(v)
                    dist[v] = nd
                    heappush(heap, (nd, v))
        for v in touched:
            dist[v] = INF

    with open(out_path, "w") as f:
        f.write("\n".join(str(a) for a in ans))
        f.write("\n")


def main():
    if len(sys.argv) >= 3:
        in_path, out_path = sys.argv[1], sys.argv[2]
    else:
        in_dir = "/input"
        out_dir = "/output"
        names = os.listdir(in_dir)
        in_name = names[0]
        in_path = os.path.join(in_dir, in_name)
        stem = in_name[:-3] if in_name.endswith(".in") else in_name
        out_path = os.path.join(out_dir, stem + ".out")
        os.makedirs(out_dir, exist_ok=True)
    solve(in_path, out_path)


if __name__ == "__main__":
    main()
