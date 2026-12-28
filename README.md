# City Navigation

A command-line city route planner built with a directed, weighted graph and
Dijkstra's shortest-path algorithm. Road distances are stored in kilometers.

## Features

- Lists the locations available in the route data.
- Finds and displays the shortest route and total distance.
- Shows intermediate stops and the ordered locations on the route.
- Reports invalid locations and destinations with no reachable route.
- Supports repeated searches in one run.

## Route data

By default, `Graph` loads `script/all_routes.csv`. The CSV must include
`origin`, `destination`, `distance_kilometers`, and `status` columns. Rows
whose status is `ok` are added to the graph; other rows are ignored.

Routes are directed: a row from one location to another does not imply a
reverse route. Add a separate row for the reverse direction. If the CSV
contains duplicate routes for the same origin and destination, the graph keeps
the shortest distance.

## Run the application

From the project root, run:

```bash
python main.py
```

Choose a starting location and destination from the displayed list. The CLI
prints the route, distance in kilometers, and number of intermediate stops.
Enter `y` to search again or `n` to exit.

## Graph and algorithm usage

`Graph()` loads the default CSV. To load another compatible CSV, pass its path
to `Graph(csv_path)`. Locations and edges can also be added with
`add_location(location)` and `add_edge(origin, destination, distance)`.
Distances must be finite and non-negative.

The standalone function `dijkstra(graph, start, destination)` returns a
`(distance, path)` tuple. An unreachable destination returns
`(math.inf, [])`; an unknown location or a negative edge weight raises
`ValueError`.

## Run tests

The project uses Python's standard-library `unittest`:

```bash
python -m unittest discover -s test -v
```