# centroid-decomposition

Centroid decomposition of a tree - built entirely from scratch -
used here to answer "distance from `v` to the nearest marked
node" in O(log n) per operation after an O(n log n) build.

## Decisions worth knowing

- **A tree's centroid is a node whose removal splits it into
  pieces each with at most half the original node count.**
  Centroid decomposition finds the whole tree's centroid, removes
  it, recursively decomposes each resulting piece, and records
  each piece's centroid as a *child* of the centroid that produced
  it - a second tree, the centroid tree, with height O(log n)
  since every level at least halves the component size.
- **A BFS from each centroid, over its still-intact component
  before removing it, records every node's distance to that
  centroid** - every node ends up in the BFS of each of its
  O(log n) centroid-tree ancestors, which is exactly what keeps
  per-node ancestor lists short.
- **The key fact that makes nearest-marked queries work**: for
  any two nodes `u` and `v`, their lowest common ancestor in the
  centroid tree lies on the actual tree path between them (its
  removal is what first separated them in the decomposition). So
  the true distance to the nearest marked node is always realized
  through *some* centroid ancestor of `v`.
- **`mark(u)` updates, at every centroid ancestor of `u`, the best
  known distance from that centroid to any marked node**;
  `nearest_marked_distance(v)` takes the minimum, over `v`'s own
  centroid ancestors, of `distance(v, centroid) + best_marked(centroid)`.

## Usage

```python
from centroid_decomposition import CentroidDecomposition

edges = [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6), (4, 7), (4, 8), (6, 9)]
network = CentroidDecomposition(10, edges)

network.mark(9)                         # a fire station opens in town 9
network.nearest_marked_distance(7)      # distance from town 7 to the nearest station
```

## Tests

`pytest` (9 tests) plus an end-to-end demo: a road-network
nearest-fire-station scenario with stations opening over time, a
star-shaped-tree edge case (the root is its own centroid on the
very first call), a straight-line-tree edge case, and 20 random
trees (up to 30 nodes) with incremental marking matched against
brute-force BFS distances.

- `test_many_random_trees_and_marking_sequences_match_brute_force_bfs`
  is the strongest available correctness check - confirming
  `nearest_marked_distance` matches a brute-force minimum over BFS
  distances to every marked node, across many random tree shapes
  and marking sequences, which is exactly what would catch a bug
  in centroid-finding or in the ancestor-distance bookkeeping.

## Known limitations

- The tree's shape is fixed at construction time; there is no
  support for adding or removing edges afterward.
- Nodes can only be marked, never unmarked - `_best_marked_distance`
  only ever decreases, so removing a mark would require rebuilding
  it from the remaining marked nodes rather than a simple update.
