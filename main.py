from algorithm import dijkstra
from graph import Graph


def _display_locations(graph):
    print("\nAvailable locations:")
    for location in sorted(graph.adjacency_list):
        print(f"  - {location}")


def _display_route(graph, start, destination, distance, path):
    print(f"\nStarting point: {start}")
    print(f"Destination:    {destination}")
    print("\nShortest route:")

    for index, location in enumerate(path):
        print(location)
        if index < len(path) - 1:
            next_location = path[index + 1]
            leg_distance = graph.get_neighbors(location)[next_location]
            print(f"    |  {leg_distance:.2f} km\n    v")

    stops = max(0, len(path) - 2)
    print(f"\nNumber of intermediate stops: {stops}")
    print(f"Total distance: {distance:.2f} km")


def main():
    graph = Graph()

    while True:
        _display_locations(graph)
        start = input("\nStarting location: ").strip()
        if not graph.has_location(start):
            print(f"Unknown starting location: {start}")
            continue

        destination = input("Destination: ").strip()
        if not graph.has_location(destination):
            print(f"Unknown destination location: {destination}")
            continue

        try:
            distance, path = dijkstra(graph, start, destination)
        except ValueError as error:
            print(f"Unable to calculate route: {error}")
            continue

        if path:
            _display_route(graph, start, destination, distance, path)
        else:
            print(f"\nNo route found from {start} to {destination}.")

        while True:
            answer = input("\nWould you like to search for another route? (y/n): ")
            answer = answer.strip().lower()
            if answer in ("y", "yes"):
                break
            if answer in ("n", "no"):
                print("Goodbye.")
                return
            print("Please answer y or n.")


if __name__ == "__main__":
    main()