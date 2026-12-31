import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import main
from graph import Graph


class TestMain(unittest.TestCase):
    def run_cli(self, answers, graph=None):
        output = io.StringIO()
        if graph is None:
            graph = Graph()
        with patch.object(main, "Graph", return_value=graph):
            with patch("builtins.input", side_effect=answers):
                with redirect_stdout(output):
                    main.main()
        return output.getvalue()

    def test_invalid_locations_and_repeated_search(self):
        output = self.run_cli(
            [
                "Unknown",
                "Phsar Daeum Kor",
                "Unknown",
                "Deers Garden",
                "Phsar Daeum Kor",
                "y",
                "Deers Garden",
                "Phsar Daeum Kor",
                "n",
            ]
        )

        self.assertIn("Unknown starting location: Unknown", output)
        self.assertIn("Unknown destination location: Unknown", output)
        self.assertIn("Shortest route:", output)
        self.assertEqual(output.count("Total distance:"), 2)
        self.assertIn("Number of intermediate stops:", output)
        self.assertIn("Goodbye.", output)

    def test_unreachable_route_is_reported(self):
        graph = Graph()
        graph.adjacency_list.clear()
        graph.add_location("Phnom Penh Night Market")
        graph.add_location("Phsar Daeum Kor")
        output = self.run_cli(
            ["Phnom Penh Night Market", "Phsar Daeum Kor", "n"], graph
        )

        self.assertIn(
            "No route found from Phnom Penh Night Market to Phsar Daeum Kor.",
            output,
        )
        self.assertNotIn("Total distance:", output)

    def test_same_start_and_destination_has_zero_intermediate_stops(self):
        output = self.run_cli(
            ["Phsar Daeum Kor", "Phsar Daeum Kor", "n"]
        )

        self.assertIn("Number of intermediate stops: 0", output)
        self.assertIn("Total distance: 0.00 km", output)

    def test_route_displays_distance_for_each_leg(self):
        graph = Graph()
        graph.adjacency_list.clear()
        graph.add_edge("A", "B", 1.25)
        graph.add_edge("B", "C", 2.5)

        output = self.run_cli(["A", "C", "n"], graph)

        self.assertIn("|  1.25 km", output)
        self.assertIn("|  2.50 km", output)
        self.assertIn("Total distance: 3.75 km", output)


if __name__ == "__main__":
    unittest.main()
