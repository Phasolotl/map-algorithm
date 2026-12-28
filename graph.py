import csv
import math
from pathlib import Path


class Graph:
    def __init__(self, csv_path=None):
        self.adjacency_list = {}
        if csv_path is None:
            csv_path = Path(__file__).resolve().parent / "script" / "all_routes.csv"
        self._load_routes(csv_path)

    def _load_routes(self, csv_path):
        with open(csv_path, newline="", encoding="utf-8-sig") as route_file:
            reader = csv.DictReader(route_file)
            required_columns = {"origin", "destination", "distance_kilometers", "status"}
            if reader.fieldnames is None or not required_columns.issubset(reader.fieldnames):
                raise ValueError(
                    "Route CSV must contain origin, destination, "
                    "distance_kilometers, and status columns"
                )

            for row_number, row in enumerate(reader, start=2):
                if row["status"].strip().lower() != "ok":
                    continue

                try:
                    distance = float(row["distance_kilometers"])
                except (TypeError, ValueError) as error:
                    raise ValueError(
                        f"Invalid distance on CSV row {row_number}"
                    ) from error

                self.add_edge(row["origin"], row["destination"], distance)

    def add_location(self, location):
        if not isinstance(location, str) or not location.strip():
            raise ValueError("Location must be a non-empty string")
        self.adjacency_list.setdefault(location.strip(), {})

    def add_edge(self, origin, destination, distance):
        try:
            distance = float(distance)
        except (TypeError, ValueError) as error:
            raise ValueError("Distance must be a finite, non-negative number") from error
        if not math.isfinite(distance) or distance < 0:
            raise ValueError("Distance must be a finite, non-negative number")

        self.add_location(origin)
        self.add_location(destination)
        neighbors = self.adjacency_list[origin.strip()]
        destination = destination.strip()
        neighbors[destination] = min(neighbors.get(destination, distance), distance)

    def get_neighbors(self, location):
        return self.adjacency_list.get(location.strip(), {})

    def has_location(self, location):
        return location.strip() in self.adjacency_list