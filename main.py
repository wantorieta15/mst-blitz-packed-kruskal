#!/usr/bin/env python3
"""Minimum Spanning Tree Blitz solver (packed-int Kruskal).

Reads the single ``<id>.in`` file from the input directory and writes
the exact MST total weight (or ``-1`` when disconnected) to
``<id>.out`` in the output directory.

Input format:
    n m
    u v w      (m lines, 0-based vertices, loops / multi-edges allowed)

Constraints: n <= 50000, m <= 100000, 0 <= w < 2**62.
A single vertex (n == 1) has MST weight 0.

Approach
--------
Every edge is packed into one Python int as ``(w << 32) | (u << 16) | v``.
Because u, v < 50000 < 65536 they fit in 16 bits each, so sorting the
packed ints sorts edges by weight first -- exactly the order Kruskal
needs -- without tuples or key functions. A plain union-find with path
halving (no rank array, attach rv under ru) then scans edges in that
order, stopping as soon as n - 1 edges have been taken.

Only the Python standard library is used.
"""

import os


def solve() -> None:
    input_dir = os.environ.get("MST_INPUT_DIR", "/input")
    output_dir = os.environ.get("MST_OUTPUT_DIR", "/output")

    # Find the single input file.
    name = None
    for entry in os.listdir(input_dir):
        if entry.endswith(".in"):
            name = entry
            break
    if name is None:
        return

    with open(os.path.join(input_dir, name), "rb") as f:
        data = f.read()

    nums = list(map(int, data.split()))
    n = nums[0]
    m = nums[1]

    if n == 1:
        answer = 0
    elif m < n - 1:
        # Fewer edges than a spanning tree needs: cannot be connected.
        answer = -1
    else:
        # Pack each edge into a single int: (w << 32) | (u << 16) | v.
        # Sorting these ints sorts by (w, u, v), i.e. by weight first.
        # Self-loops can never join two components, so drop them here
        # instead of paying to sort and scan them in the main loop.
        edges = [
            (nums[i + 2] << 32) | (nums[i] << 16) | nums[i + 1]
            for i in range(2, len(nums), 3)
            if nums[i] != nums[i + 1]
        ]
        edges.sort()

        parent = list(range(n))
        total = 0
        taken = 0
        need = n - 1

        for e in edges:
            u = (e >> 16) & 65535
            v = e & 65535

            # Find root of u with path halving.
            ru = u
            while parent[ru] != ru:
                parent[ru] = parent[parent[ru]]
                ru = parent[ru]

            # Find root of v with path halving.
            rv = v
            while parent[rv] != rv:
                parent[rv] = parent[parent[rv]]
                rv = parent[rv]

            if ru != rv:
                parent[rv] = ru
                total += e >> 32
                taken += 1
                if taken == need:
                    break

        answer = total if taken == need else -1

    os.makedirs(output_dir, exist_ok=True)
    out_path = os.path.join(output_dir, name[:-3] + ".out")
    # Write directly (no tempfile / atomic replace) and make the file
    # readable by the grader, which may run as a different user.
    with open(out_path, "w") as f:
        f.write(str(answer) + "\n")
    os.chmod(out_path, 0o644)


if __name__ == "__main__":
    solve()
