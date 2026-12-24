"""Centroid decomposition of a tree - built from scratch - used
here to answer "what is the distance from node `v` to the nearest
*marked* node", with nodes markable at any time, in O(log n) per
operation after an O(n log n) build.

## Building the centroid tree

A tree's **centroid** is a node whose removal splits it into
pieces, each with at most half the original node count. Centroid
decomposition finds the centroid of the whole tree, removes it,
recursively decomposes each resulting piece the same way, and
records each piece's centroid as a *child* of the centroid that
produced it - forming a second tree (the **centroid tree**) with
height O(log n), since every level at least halves the component
size.

## Why this answers nearest-marked-node queries

While decomposing, a BFS from each centroid (over its still-intact
component, before removing it) records every node's distance to
that centroid. Every node ends up appearing in the BFS of each of
its O(log n) centroid-tree ancestors - stored as `_ancestors[node]`,
a list of `(centroid, distance_to_centroid)` pairs.

The key fact making this work: **for any two nodes `u` and `v`,
their lowest common ancestor in the centroid tree lies on the
actual tree path between them** (because that ancestor's removal
is what first separated `u` and `v` into different pieces, in the
original decomposition). So the true distance from `v` to the
nearest marked node is always realized through *some* centroid
ancestor of `v`: `marking(u)` records, at every centroid ancestor
of `u`, the best (smallest) distance from that centroid to any
marked node seen so far; `nearest_marked_distance(v)` then just
takes the minimum, over `v`'s own centroid ancestors, of
`distance(v, centroid) + best_marked_distance(centroid)`.
"""

from __future__ import annotations

__all__ = ["CentroidDecomposition"]


class CentroidDecomposition:
    """A fixed tree of `n` nodes (0-indexed), supporting `mark`
    and `nearest_marked_distance` via centroid decomposition."""

    def __init__(self, n: int, edges: list[tuple[int, int]]) -> None:
        self._n = n
        self._adjacency: list[list[int]] = [[] for _ in range(n)]
        for a, b in edges:
            self._adjacency[a].append(b)
            self._adjacency[b].append(a)

        self._removed = [False] * n
        self._ancestors: list[list[tuple[int, int]]] = [[] for _ in range(n)]
        self._best_marked_distance = [float("inf")] * n
        self._is_marked = [False] * n

        if n > 0:
            self._decompose(0)

    def _component_nodes(self, start: int) -> list[int]:
        visited = {start}
        order = [start]
        stack = [start]
        while stack:
            current = stack.pop()
            for neighbor in self._adjacency[current]:
                if not self._removed[neighbor] and neighbor not in visited:
                    visited.add(neighbor)
                    order.append(neighbor)
                    stack.append(neighbor)
        return order

    def _subtree_sizes(self, start: int, component: set) -> dict:
        size = {}
        parent = {start: None}
        order = [start]
        stack = [start]
        while stack:
            current = stack.pop()
            for neighbor in self._adjacency[current]:
                if neighbor in component and neighbor not in parent:
                    parent[neighbor] = current
                    order.append(neighbor)
                    stack.append(neighbor)

        for node in reversed(order):
            size[node] = 1
            for neighbor in self._adjacency[node]:
                if neighbor in component and parent.get(neighbor) == node:
                    size[node] += size[neighbor]
        return size

    def _find_centroid(self, start: int) -> int:
        component = set(self._component_nodes(start))
        total = len(component)
        size = self._subtree_sizes(start, component)

        current = start
        parent = None
        while True:
            heaviest_child = None
            heaviest_child_size = 0
            for neighbor in self._adjacency[current]:
                if neighbor in component and neighbor != parent and size.get(neighbor, 0) < size[current]:
                    if size[neighbor] > heaviest_child_size:
                        heaviest_child_size = size[neighbor]
                        heaviest_child = neighbor

            remainder = total - size[current]
            if heaviest_child_size <= total // 2 and remainder <= total // 2:
                return current

            parent = current
            current = heaviest_child

    def _decompose(self, start: int) -> None:
        centroid = self._find_centroid(start)

        distances = self._bfs_distances(centroid)
        for node, distance in distances.items():
            self._ancestors[node].append((centroid, distance))

        self._removed[centroid] = True
        for neighbor in self._adjacency[centroid]:
            if not self._removed[neighbor]:
                self._decompose(neighbor)

    def _bfs_distances(self, start: int) -> dict:
        distances = {start: 0}
        queue = [start]
        head = 0
        while head < len(queue):
            current = queue[head]
            head += 1
            for neighbor in self._adjacency[current]:
                if not self._removed[neighbor] and neighbor not in distances:
                    distances[neighbor] = distances[current] + 1
                    queue.append(neighbor)
        return distances

    def mark(self, node: int) -> None:
        """Marks `node`, updating every one of its O(log n)
        centroid ancestors' best-known distance to a marked node."""
        self._is_marked[node] = True
        for centroid, distance in self._ancestors[node]:
            if distance < self._best_marked_distance[centroid]:
                self._best_marked_distance[centroid] = distance

    def nearest_marked_distance(self, node: int) -> float:
        """Returns the distance from `node` to the nearest marked
        node, or `float("inf")` if none is marked yet."""
        best = float("inf")
        for centroid, distance in self._ancestors[node]:
            candidate = distance + self._best_marked_distance[centroid]
            if candidate < best:
                best = candidate
        return best

    def is_marked(self, node: int) -> bool:
        return self._is_marked[node]
