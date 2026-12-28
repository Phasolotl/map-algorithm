"""Query Google Routes API for the shortest driving route between landmarks."""

import argparse
import csv
import json
import math
import os
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from dotenv import load_dotenv

ROUTES_API_URL = "https://routes.googleapis.com/directions/v2:computeRoutes"
REQUEST_TIMEOUT_SECONDS = 30
OUTPUT_COLUMNS = (
    "origin",
    "destination",
    "distance_meters",
    "distance_kilometers",
    "duration",
    "selected_route",
    "routes_considered",
    "route_labels",
    "status",
)


class RoutesApiError(Exception):
    """Raised when Google Routes API cannot return a usable response."""


def load_landmarks(csv_path):
    """Load landmarks from a CSV with name, latitude, and longitude columns."""
    landmarks = {}
    with open(csv_path, "r", encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        required_columns = {"name", "latitude", "longitude"}
        if reader.fieldnames is None or not required_columns.issubset(reader.fieldnames):
            raise ValueError(
                "Landmark CSV must contain the columns: name, latitude, longitude."
            )

        for line_number, row in enumerate(reader, start=2):
            name = (row.get("name") or "").strip()
            if not name:
                raise ValueError(
                    "Landmark name is missing on CSV line {}.".format(line_number)
                )
            if name in landmarks:
                raise ValueError(
                    "Duplicate landmark name {!r} on CSV line {}.".format(name, line_number)
                )

            try:
                latitude = float(row["latitude"])
                longitude = float(row["longitude"])
            except (TypeError, ValueError):
                raise ValueError(
                    "Invalid coordinates for {!r} on CSV line {}.".format(name, line_number)
                ) from None

            if (
                not math.isfinite(latitude)
                or not math.isfinite(longitude)
                or not -90 <= latitude <= 90
                or not -180 <= longitude <= 180
            ):
                raise ValueError(
                    "Coordinates out of range for {!r} on CSV line {}.".format(
                        name, line_number
                    )
                )

            landmarks[name] = {"latitude": latitude, "longitude": longitude}

    return landmarks


def fetch_routes(origin, destination, api_key):
    """Return all alternative driving routes Google provides for a landmark pair."""
    request_body = {
        "origin": {"location": {"latLng": origin}},
        "destination": {"location": {"latLng": destination}},
        "travelMode": "DRIVE",
        "routingPreference": "TRAFFIC_UNAWARE",
        "computeAlternativeRoutes": True,
    }
    request = Request(
        ROUTES_API_URL,
        data=json.dumps(request_body).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "X-Goog-Api-Key": api_key,
            "X-Goog-FieldMask": "routes.distanceMeters,routes.duration,routes.routeLabels",
        },
        method="POST",
    )

    try:
        with urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            response_data = json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        raise RoutesApiError(
            "Google Routes API returned HTTP {}.".format(error.code)
        ) from None
    except URLError as error:
        raise RoutesApiError(
            "Could not reach Google Routes API: {}.".format(error.reason)
        ) from None
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise RoutesApiError("Google Routes API returned invalid JSON.") from None

    if not isinstance(response_data, dict):
        raise RoutesApiError("Google Routes API returned an unexpected response.")
    if "error" in response_data:
        error = response_data["error"]
        if isinstance(error, dict):
            message = error.get("message", "The API rejected the request.")
        else:
            message = str(error)
        raise RoutesApiError("Google Routes API error: {}.".format(message))

    routes = response_data.get("routes", [])
    if not isinstance(routes, list):
        raise RoutesApiError("Google Routes API returned an invalid routes list.")
    return routes


def shortest_route(origin_name, destination_name, landmarks, api_key):
    """Return a CSV-ready result containing the shortest route for a pair."""
    origin = landmarks[origin_name]
    destination = landmarks[destination_name]
    routes = fetch_routes(origin, destination, api_key)

    if not routes:
        return {
            "origin": origin_name,
            "destination": destination_name,
            "distance_meters": "",
            "distance_kilometers": "",
            "duration": "",
            "selected_route": "",
            "routes_considered": 0,
            "route_labels": "",
            "status": "no_route",
        }

    for route in routes:
        distance = route.get("distanceMeters") if isinstance(route, dict) else None
        if (
            isinstance(distance, bool)
            or not isinstance(distance, int)
            or distance < 0
        ):
            raise RoutesApiError("Google Routes API returned a route with invalid distance.")

    selected_index, selected = min(
        enumerate(routes, start=1), key=lambda item: item[1]["distanceMeters"]
    )
    labels = selected.get("routeLabels", [])
    if not isinstance(labels, list) or not all(isinstance(label, str) for label in labels):
        raise RoutesApiError("Google Routes API returned invalid route labels.")

    distance_meters = selected["distanceMeters"]
    return {
        "origin": origin_name,
        "destination": destination_name,
        "distance_meters": distance_meters,
        "distance_kilometers": "{:.3f}".format(distance_meters / 1000),
        "duration": selected.get("duration", ""),
        "selected_route": selected_index,
        "routes_considered": len(routes),
        "route_labels": ";".join(labels),
        "status": "ok",
    }


def write_results(csv_path, results):
    """Write route results to a CSV file."""
    with open(csv_path, "w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=OUTPUT_COLUMNS)
        writer.writeheader()
        writer.writerows(results)


def build_argument_parser():
    parser = argparse.ArgumentParser(
        description=(
            "Find the shortest-distance Google driving route for selected landmark pairs. "
            "The input CSV must have name, latitude, and longitude columns."
        ),
        epilog=(
            "Example: python get_map_route.py --landmarks landmarks.csv "
            '--pair "Central Station" "City Hall" --output routes.csv. '
            "Set GOOGLE_MAPS_API_KEY in the environment before running."
        ),
    )
    parser.add_argument(
        "--landmarks",
        required=True,
        help="CSV file containing name, latitude, and longitude columns.",
    )
    parser.add_argument(
        "--pair",
        nargs=2,
        action="append",
        metavar=("ORIGIN", "DESTINATION"),
        required=True,
        help="Landmark names to route between; may be supplied more than once.",
    )
    parser.add_argument(
        "--output",
        default="routes.csv",
        help="Output CSV path (default: routes.csv).",
    )
    return parser


def main(argv=None):
    load_dotenv()
    parser = build_argument_parser()
    args = parser.parse_args(argv)
    api_key = os.getenv("GOOGLE_MAPS_API_KEY")
    if not api_key:
        parser.error("set the GOOGLE_MAPS_API_KEY environment variable before running")

    try:
        landmarks = load_landmarks(args.landmarks)
        for origin_name, destination_name in args.pair:
            if origin_name not in landmarks:
                raise ValueError("Unknown origin landmark: {!r}.".format(origin_name))
            if destination_name not in landmarks:
                raise ValueError(
                    "Unknown destination landmark: {!r}.".format(destination_name)
                )

        results = [
            shortest_route(origin, destination, landmarks, api_key)
            for origin, destination in args.pair
        ]
        write_results(args.output, results)
    except (OSError, ValueError, RoutesApiError) as error:
        print("Error: {}".format(error), file=sys.stderr)
        return 1

    print("Wrote {} route result(s) to {}.".format(len(results), args.output))
    return 0


if __name__ == "__main__":
    sys.exit(main())