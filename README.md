![Minimum Spanning Tree Blitz](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)
![Rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/wantorieta15/mst-blitz-packed-kruskal/rank.svg)
![Reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/wantorieta15/mst-blitz-packed-kruskal/reward.svg)

Bounty: [Minimum Spanning Tree Blitz on make.fun](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

# Minimum Spanning Tree Blitz

Fast exact MST solver for the Make Fun "Minimum Spanning Tree Blitz"
bounty. Python 3.13, standard library only.

## Interface

- Reads the single `<id>.in` file in `/input` (override with the
  `MST_INPUT_DIR` environment variable for local testing).
- Writes the answer to `/output/<id>.out` (override with
  `MST_OUTPUT_DIR`), directly via `open()` with mode `0o644`.
- Input: first line `n m`, then `m` lines `u v w` with 0-based
  vertices. Loops and multi-edges are allowed.
  Constraints: `n <= 50000`, `m <= 100000`, `0 <= w < 2**62`.
- Output: one line with the exact total MST weight, or `-1` if the
  graph is disconnected. `n == 1` yields `0`.

## Approach: packed-int Kruskal

Each edge is packed into a single Python int as
`(w << 32) | (u << 16) | v`. Since `u, v < 50000 < 65536`, each fits
in 16 bits, so sorting the packed ints orders edges by weight first —
exactly Kruskal's order — with no tuples and no key function, which
is measurably faster in CPython than sorting `(w, u, v)` tuples.

A union-find with path halving and no rank array (attach `rv` under
`ru`) scans the sorted edges, decoding `u`, `v`, `w` with shifts and
masks, and stops as soon as `n - 1` edges are taken. Early exits:
`n == 1` answers `0`, and `m < n - 1` answers `-1` without sorting.

Input is parsed in one shot with `list(map(int, data.split()))` over
the raw bytes, avoiding per-line Python overhead.

## Complexity

- Time: `O(m log m)` dominated by the packed-int sort; union-find
  operations are near-constant amortized (`O(alpha(n))`).
- Memory: `O(n + m)` for the parent array, the parsed ints, and the
  packed edge list.

Weights up to `2**62 - 1` and totals over up to `n - 1` edges are
handled exactly with Python's arbitrary-precision ints.
