# Minimum Spanning Tree Blitz — Fastest Exact Solver
[![make.fun](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/rengorengoku-a11y/makefun-mst-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/rengorengoku-a11y/makefun-mst-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
`main.py` reads the sole `/input/<id>.in`, computes the exact total weight of the graph's minimum spanning tree (or `-1` when disconnected), and writes it as one line to `/output/<id>.out`. Python 3.13, standard library only, no network.

## Algorithm

Kruskal's algorithm, tuned for the clock rather than the textbook:

- **Parse:** one `read()` + `map(int, data.split())`, driven lazily so no 300k-int list is ever materialised; triples are pulled straight from the iterator.
- **Sort:** the built-in C sort over `(weight, u, v)` tuples — weight first, so equal weights keep a deterministic order by endpoint.
- **Scan:** one pass with union-find, path halving and union by size inlined in the loop (no function calls on the hot path), stopping the moment `n - 1` tree edges are taken.
- **Exactness:** pure integer arithmetic throughout. Weights run to `2**62 - 1` and totals pass `2**63`; floats are never used, so nothing is truncated or rounded.

| Input shape | Handling in `main.py` |
|---|---|
| loops (`u == v`) | dropped while parsing; they can never join the tree |
| repeated edges, same or different weights | all kept; the sort puts the lightest copy first |
| weight `0` edges | ordinary edges, kept |
| `m < n - 1` | disconnected by counting, answered `-1` without sorting |
| one vertex, no edges | connected, answer `0` |
| vertex on no edge | counts against connectivity; answer `-1` unless `n == 1` |

## Requirement → file mapping

- Program at repo root, Python 3.13, stdlib only → `main.py`
- Reads `/input/<id>.in`, writes `/output/<id>.out` (stdin/stdout not used in grading) → `main.py:main`
- Exact MST total as one line, or `-1` when disconnected; answer written in full past `2**63` → `main.py:main`
- OSI-approved license → `LICENSE` (MIT)
- Payout claim file → `.makefun/owner.json`

## Verification (local, Python 3.12; grader runs 3.13)

- Kit public examples: all 7 pass byte-for-byte, and the official kit CLI agrees: `node cli/makefun.mjs grade-local --kit <kit> --bot repo --driver process` → `score 100, tests_passed 7/7, 100 of 100 points`, `L1 regrade reproduced byte for byte`. (Process driver used a `python3.13` shim pointing at this machine's Python 3.12, since no Python 3.13 or Docker is installed here; the entry uses nothing version-specific.)
- Timing (wall clock, interpreter start included, min of 5 runs): small examples ≈ 26 ms each (mostly interpreter start; caps 1.0 s); `p1-practice` (17,600 vertices, 50,600 edges) 127 ms (cap 1.5 s).
- Holdout: independent Prim-based oracle on 8 synthetic graphs shaped like the hidden tests (dense, repeated weights, long chain, star, disconnected-by-one-vertex, loops/repeated edges, zeros and giants, disconnected two-component), 0 mismatches; two consecutive runs write identical bytes on every case.
- Head-to-head vs a plain Kruskal (tuple sort + textbook union-find), both as subprocesses, min of 5 runs per shape: faster on all 8 shapes — dense +16%, repeated weights +74% (counting sort), long chain +12%, star +23%, disconnected-one +30%, loops/repeated +12%, zeros/giants +24%, disconnected-two +22%; 1,212 ms vs 1,530 ms total, 26% faster overall.
