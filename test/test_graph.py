import math
import unittest

from graph import Graph


class TestGraph(unittest.TestCase):
    def setUp(self):
        self.graph = Graph()
        self.graph.adjacency_list.clear()

    def test_add_location(self):
        self.graph.add_location("Library")

        self.assertTrue(self.graph.has_location("Library"))

    def test_add_duplicate_location(self):
        self.graph.add_location("Library")
        self.graph.add_location("Library")

        self.assertEqual(len(self.graph.adjacency_list), 1)

    def test_add_edge(self):
        self.graph.add_edge("Library", "Museum", 2.5)

        self.assertEqual(self.graph.get_neighbors("Library"), {"Museum": 2.5})

    def test_reverse_edge_only_exists_when_added(self):
        self.graph.add_edge("Library", "Museum", 2.5)

        self.assertEqual(self.graph.get_neighbors("Museum"), {})

        self.graph.add_edge("Museum", "Library", 3.0)
        self.assertEqual(self.graph.get_neighbors("Museum"), {"Library": 3.0})

    def test_duplicate_edge_keeps_shortest_distance(self):
        self.graph.add_edge("Library", "Museum", 4.0)
        self.graph.add_edge("Library", "Museum", 7.0)
        self.graph.add_edge("Library", "Museum", 2.0)

        self.assertEqual(self.graph.get_neighbors("Library"), {"Museum": 2.0})

    def test_negative_and_infinite_distances_are_rejected(self):
        for distance in (-1, math.inf):
            with self.subTest(distance=distance):
                with self.assertRaises(ValueError):
                    self.graph.add_edge("Library", "Museum", distance)

    def test_empty_location_is_rejected(self):
        with self.assertRaises(ValueError):
            self.graph.add_location(" ")

    def test_unknown_location_has_no_neighbors(self):
        self.assertEqual(self.graph.get_neighbors("Unknown"), {})

    def test_loads_csv_locations_and_edges(self):
        graph = Graph()

        self.assertEqual(len(graph.adjacency_list), 12)
        self.assertEqual(
            sum(len(neighbors) for neighbors in graph.adjacency_list.values()),
            132,
        )


if __name__ == "__main__":
    unittest.main()