"""Exact minimum spanning tree solver (Python 3.13, standard library only).

Reads one graph from the sole file in the input mount
(MAKEFUN_INPUT_DIR, default /input) and writes the total weight of its
minimum spanning tree, or -1 when the graph is not connected, as one line
to the output mount (MAKEFUN_OUTPUT_DIR, default /output) as
/output/<id>.out. Standard input and standard output are not used.

Method: Kruskal's algorithm. Edges are sorted by weight with the
built-in (C) sort, then scanned once with a union-find that uses path
halving and union by size, both inlined in the scan loop so the hot path
has no function calls. When the weights span at most 256, counting sort
replaces the comparison sort instead: every edge in one bucket shares
a weight, and the MST total is the same for any order of equal-weight
edges. All arithmetic is exact integer arithmetic:
weights run to 2**62 - 1 and totals pass 2**63, so floats are never
touched, and no weight is truncated or rounded anywhere.

Correctness notes, each matching a case the brief calls out:
  * loops (u == v) can never join the tree and are dropped while parsing;
  * repeated edges between the same vertices are all kept, since the
    lightest copy is the one the tree wants and the sort orders them;
  * weight 0 edges are ordinary edges and are kept;
  * a graph with fewer than n - 1 edges cannot be connected, so it is
    answered -1 without sorting anything;
  * a single vertex with no edges is connected and its answer is 0;
  * vertices on no edge still count: the scan only stops early once
    n - 1 tree edges are taken, otherwise the answer is -1.
"""

import os


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

    name = None
    for entry in os.listdir(in_dir):
        if entry.endswith(".in"):
            name = entry
            break
    if name is None:
        name = os.listdir(in_dir)[0]

    with open(os.path.join(in_dir, name), "rb") as handle:
        data = handle.read()

    it = map(int, data.split())
    n = next(it)
    m = next(it)

    if m < n - 1:
        # Fewer edges than a spanning tree needs: disconnected, no
        # matter what the edges are (loops included).
        answer = -1
    else:
        # (weight, u, v) triples; the sort orders by weight first, so
        # equal weights keep a deterministic order by endpoint.
        edges = [(w, u, v) for u, v, w in zip(it, it, it) if u != v]

        parent = list(range(n))
        size = [1] * n
        par = parent
        sz = size
        total = 0
        taken = 0
        need = n - 1

        if edges:
            lo = min(edges)[0]
            hi = max(edges)[0]
        else:
            lo = hi = 0

        if hi - lo <= 256:
            # Tiny weight range (the repeated-weights shape): counting
            # sort beats the comparison sort, and every edge in one
            # bucket shares a weight, so the scan takes it from the
            # bucket instead of the tuple. The MST total does not
            # depend on the order of equal-weight edges, and the
            # bucket order is the input order, so runs stay identical.
            buckets = [[] for _ in range(hi - lo + 1)]
            for w, u, v in edges:
                buckets[w - lo].append((u, v))
            done = False
            for bi, bucket in enumerate(buckets):
                w = lo + bi
                for u, v in bucket:
                    while par[u] != u:
                        par[u] = par[par[u]]
                        u = par[u]
                    ru = u
                    while par[v] != v:
                        par[v] = par[par[v]]
                        v = par[v]
                    if ru != v:
                        if sz[ru] < sz[v]:
                            ru, v = v, ru
                        par[v] = ru
                        sz[ru] += sz[v]
                        total += w
                        taken += 1
                        if taken == need:
                            done = True
                            break
                if done:
                    break
        else:
            edges.sort()
            for w, u, v in edges:
                while par[u] != u:
                    par[u] = par[par[u]]
                    u = par[u]
                ru = u
                while par[v] != v:
                    par[v] = par[par[v]]
                    v = par[v]
                if ru != v:
                    if sz[ru] < sz[v]:
                        ru, v = v, ru
                    par[v] = ru
                    sz[ru] += sz[v]
                    total += w
                    taken += 1
                    if taken == need:
                        break

        answer = total if taken == need else -1

    stem = name[:-3] if name.endswith(".in") else name
    with open(os.path.join(out_dir, stem + ".out"), "wb") as handle:
        handle.write(str(answer).encode("ascii"))
        handle.write(b"\n")


if __name__ == "__main__":
    main()
