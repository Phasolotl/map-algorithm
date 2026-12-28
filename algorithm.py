import heapq
import math


def dijkstra(graph, start, destination):
    """Return the shortest distance in kilometers and its location path.

    An unreachable destination returns ``(math.inf, [])``. Unknown locations
    and negative edge weights raise ``ValueError``.
    """
    start = start.strip()
    destination = destination.strip()

    if not graph.has_location(start):
        raise ValueError(f"Unknown start location: {start}")
    if not graph.has_location(destination):
        raise ValueError(f"Unknown destination location: {destination}")
    if start == destination:
        return 0.0, [start]

    distances = {start: 0.0}
    previous_locations = {}
    priority_queue = [(0.0, start)]

    while priority_queue:
        current_distance, current_location = heapq.heappop(priority_queue)
        if current_distance > distances[current_location]:
            continue
        if current_location == destination:
            break

        for neighbor, edge_distance in graph.get_neighbors(current_location).items():
            if edge_distance < 0:
                raise ValueError("Dijkstra's algorithm cannot use negative edge weights")

            new_distance = current_distance + edge_distance
            if new_distance < distances.get(neighbor, math.inf):
                distances[neighbor] = new_distance
                previous_locations[neighbor] = current_location
                heapq.heappush(priority_queue, (new_distance, neighbor))

    if destination not in distances:
        return math.inf, []

    path = [destination]
    while path[-1] != start:
        path.append(previous_locations[path[-1]])
    path.reverse()
    return distances[destination], path