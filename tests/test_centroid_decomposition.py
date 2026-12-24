import random

from centroid_decomposition import CentroidDecomposition


def _all_pairs_distance(n, edges):
    adjacency = {i: [] for i in range(n)}
    for a, b in edges:
        adjacency[a].append(b)
        adjacency[b].append(a)

    distance = [[None] * n for _ in range(n)]
    for source in range(n):
        dist = {source: 0}
        queue = [source]
        head = 0
        while head < len(queue):
            current = queue[head]
            head += 1
            for neighbor in adjacency[current]:
                if neighbor not in dist:
                    dist[neighbor] = dist[current] + 1
                    queue.append(neighbor)
        for target in range(n):
            distance[source][target] = dist[target]
    return distance


class TestCentroidDecomposition:
    def test_no_marked_nodes_means_infinite_distance(self):
        tree = CentroidDecomposition(3, [(0, 1), (1, 2)])
        assert tree.nearest_marked_distance(0) == float("inf")

    def test_a_marked_node_has_distance_zero_to_itself(self):
        tree = CentroidDecomposition(3, [(0, 1), (1, 2)])
        tree.mark(1)
        assert tree.nearest_marked_distance(1) == 0

    def test_nearest_marked_distance_matches_a_direct_bfs(self):
        n = 10
        edges = [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6), (4, 7), (4, 8), (6, 9)]
        distance = _all_pairs_distance(n, edges)
        tree = CentroidDecomposition(n, edges)

        tree.mark(9)
        for v in range(n):
            assert tree.nearest_marked_distance(v) == distance[v][9]

    def test_marking_a_second_node_can_only_decrease_or_keep_the_distance(self):
        n = 10
        edges = [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6), (4, 7), (4, 8), (6, 9)]
        distance = _all_pairs_distance(n, edges)
        tree = CentroidDecomposition(n, edges)

        tree.mark(9)
        tree.mark(3)
        for v in range(n):
            assert tree.nearest_marked_distance(v) == min(distance[v][9], distance[v][3])

    def test_is_marked_reflects_mark_calls(self):
        tree = CentroidDecomposition(3, [(0, 1), (1, 2)])
        assert not tree.is_marked(0)
        tree.mark(0)
        assert tree.is_marked(0)

    def test_a_single_node_tree_works(self):
        tree = CentroidDecomposition(1, [])
        assert tree.nearest_marked_distance(0) == float("inf")
        tree.mark(0)
        assert tree.nearest_marked_distance(0) == 0

    def test_a_star_shaped_tree_works(self):
        """The root is its own centroid immediately (removing it
        splits every leaf into its own singleton piece), which
        stresses the centroid-finding loop's termination on the
        very first call rather than recursing deeper."""
        edges = [(0, 1), (0, 2), (0, 3), (0, 4)]
        tree = CentroidDecomposition(5, edges)
        tree.mark(1)
        assert tree.nearest_marked_distance(3) == 2

    def test_a_straight_line_tree_works(self):
        edges = [(0, 1), (1, 2), (2, 3), (3, 4)]
        tree = CentroidDecomposition(5, edges)
        tree.mark(0)
        assert tree.nearest_marked_distance(4) == 4


class TestRandomStressAgainstBruteForce:
    def test_many_random_trees_and_marking_sequences_match_brute_force_bfs(self):
        """The core correctness property: nearest_marked_distance
        must match the minimum over a brute-force BFS distance to
        every currently marked node, across many random tree
        shapes and marking sequences - this is exactly what would
        catch a bug in centroid-finding or in the ancestor-distance
        bookkeeping."""
        rng = random.Random(1)
        for _ in range(20):
            size = rng.randint(1, 30)
            edges = [(rng.randint(0, node - 1), node) for node in range(1, size)]
            distance = _all_pairs_distance(size, edges)
            tree = CentroidDecomposition(size, edges)
            marked: set[int] = set()

            for _ in range(min(size, 15)):
                node = rng.randint(0, size - 1)
                tree.mark(node)
                marked.add(node)

                for v in range(size):
                    expected = min((distance[v][m] for m in marked), default=float("inf"))
                    assert tree.nearest_marked_distance(v) == expected
