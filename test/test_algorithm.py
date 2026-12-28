import math
import unittest

from algorithm import dijkstra
from graph import Graph


class TestDijkstra(unittest.TestCase):
    def setUp(self):
        self.graph = Graph()
        self.graph.adjacency_list.clear()

    def test_direct_connection(self):
        self.graph.add_edge("A", "B", 3.5)

        self.assertEqual(dijkstra(self.graph, "A", "B"), (3.5, ["A", "B"]))

    def test_multiple_routes_returns_shortest_route(self):
        self.graph.add_edge("A", "B", 5)
        self.graph.add_edge("A", "C", 1)
        self.graph.add_edge("C", "B", 1)

        self.assertEqual(dijkstra(self.graph, "A", "B"), (2.0, ["A", "C", "B"]))

    def test_start_equals_destination(self):
        self.graph.add_location("A")

        self.assertEqual(dijkstra(self.graph, "A", "A"), (0.0, ["A"]))

    def test_unreachable_destination(self):
        self.graph.add_location("A")
        self.graph.add_location("B")

        self.assertEqual(dijkstra(self.graph, "A", "B"), (math.inf, []))

    def test_unknown_start_raises_value_error(self):
        self.graph.add_location("B")

        with self.assertRaises(ValueError):
            dijkstra(self.graph, "Unknown", "B")

    def test_unknown_destination_raises_value_error(self):
        self.graph.add_location("A")

        with self.assertRaises(ValueError):
            dijkstra(self.graph, "A", "Unknown")

    def test_zero_weight_edges(self):
        self.graph.add_edge("A", "B", 0)
        self.graph.add_edge("B", "C", 2)

        self.assertEqual(dijkstra(self.graph, "A", "C"), (2.0, ["A", "B", "C"]))

    def test_equal_distance_routes(self):
        self.graph.add_edge("A", "B", 1)
        self.graph.add_edge("A", "C", 1)
        self.graph.add_edge("B", "D", 1)
        self.graph.add_edge("C", "D", 1)

        distance, path = dijkstra(self.graph, "A", "D")

        self.assertEqual(distance, 2.0)
        self.assertIn(path, (["A", "B", "D"], ["A", "C", "D"]))

    def test_one_way_connection(self):
        self.graph.add_edge("A", "B", 1)

        self.assertEqual(dijkstra(self.graph, "A", "B"), (1.0, ["A", "B"]))
        self.assertEqual(dijkstra(self.graph, "B", "A"), (math.inf, []))

    def test_disconnected_components(self):
        self.graph.add_edge("A", "B", 1)
        self.graph.add_edge("C", "D", 1)

        self.assertEqual(dijkstra(self.graph, "A", "D"), (math.inf, []))

    def test_negative_weight_from_external_graph_raises_value_error(self):
        self.graph.add_edge("A", "B", 1)
        self.graph.adjacency_list["A"]["B"] = -1

        with self.assertRaises(ValueError):
            dijkstra(self.graph, "A", "B")


if __name__ == "__main__":
    unittest.main()