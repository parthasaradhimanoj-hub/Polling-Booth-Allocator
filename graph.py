"""
graph.py

This module contains the Graph class used to represent geographical locations
and the connections (roads) between them.

Data Structure Used:
- Adjacency List using a Python dictionary of dictionaries.
  Example: { "AreaA": {"AreaB": 5, "AreaC": 2}, "AreaB": {"AreaA": 5} }

Why this data structure?
- A dictionary gives fast lookup for locations (average O(1)).
- An adjacency list stores only existing connections, so it saves memory for
  sparse graphs (which are common in real maps).
- It works naturally with Dijkstra's algorithm because we can quickly access
  all neighbors of a location.
"""

import heapq


class Graph:
    """Represents geographical locations and road connections."""

    def __init__(self):
        # adjacency_list maps a location name to a dictionary of neighbors.
        # Each neighbor dictionary maps neighbor_location -> distance_in_km.
        self.adjacency_list = {}

    def add_location(self, location_name):
        """
        Add a new location (vertex) to the graph.

        Returns:
            (bool, str): Success flag and message.
        """
        location_name = location_name.strip()
        if not location_name:
            return False, "Location name cannot be empty."

        if location_name in self.adjacency_list:
            return False, f"Location '{location_name}' already exists."

        self.adjacency_list[location_name] = {}
        return True, f"Location '{location_name}' added successfully."

    def location_exists(self, location_name):
        """Check whether a location exists in the graph."""
        return location_name in self.adjacency_list

    def add_connection(self, source, destination, distance):
        """
        Add an undirected road connection between two locations.

        Args:
            source (str): Starting location.
            destination (str): Ending location.
            distance (float): Distance in kilometres (must be non-negative).

        Returns:
            (bool, str): Success flag and message.
        """
        source = source.strip()
        destination = destination.strip()

        if not source or not destination:
            return False, "Source and destination cannot be empty."

        if source not in self.adjacency_list:
            return False, f"Source location '{source}' does not exist."

        if destination not in self.adjacency_list:
            return False, f"Destination location '{destination}' does not exist."

        if source == destination:
            return False, "Source and destination cannot be the same location."

        if distance < 0:
            return False, "Distance cannot be negative."

        # Add undirected edge (road goes both ways).
        self.adjacency_list[source][destination] = float(distance)
        self.adjacency_list[destination][source] = float(distance)
        return True, (
            f"Connection added: {source} <-> {destination} ({distance} km)."
        )

    def get_locations(self):
        """Return a sorted list of all location names."""
        return sorted(self.adjacency_list.keys())

    def display_graph(self):
        """Display the graph as an adjacency list."""
        if not self.adjacency_list:
            print("No locations have been added to the graph yet.")
            return

        print("\n--- Geographical Graph (Adjacency List) ---")
        for location in sorted(self.adjacency_list.keys()):
            neighbors = self.adjacency_list[location]
            if not neighbors:
                print(f"  {location} -> No connections")
            else:
                connections = ", ".join(
                    f"{neighbor} ({dist} km)"
                    for neighbor, dist in sorted(neighbors.items())
                )
                print(f"  {location} -> {connections}")

    def dijkstra(self, source):
        """
        Manually implement Dijkstra's Shortest Path Algorithm.

        This algorithm finds the shortest distance from the source location to
        every other reachable location in the graph.

        Steps:
        1. Set distance of source to 0 and all others to infinity.
        2. Push (0, source) into a min-heap priority queue.
        3. Repeatedly pop the location with the smallest known distance.
        4. For each neighbor, calculate a possible shorter distance.
        5. If shorter, update distance and push into the priority queue.
        6. Continue until the queue is empty.

        Args:
            source (str): The starting location.

        Returns:
            dict: A dictionary mapping location -> shortest distance from source.
                  Unreachable locations have distance float('inf').

        Raises:
            ValueError: If the source location does not exist in the graph.
        """
        if source not in self.adjacency_list:
            raise ValueError(f"Source location '{source}' does not exist in the graph.")

        # Step 1: Initialize distances to infinity.
        distances = {location: float("inf") for location in self.adjacency_list}
        distances[source] = 0.0

        # Step 2: Priority queue stores tuples of (distance, location).
        # heapq gives us the smallest distance first (min-heap behavior).
        priority_queue = [(0.0, source)]

        # Step 3-6: Process nodes until queue is empty.
        while priority_queue:
            current_distance, current_location = heapq.heappop(priority_queue)

            # Skip if this is an outdated (larger) distance entry.
            if current_distance > distances[current_location]:
                continue

            # Check all neighboring locations.
            for neighbor, edge_weight in self.adjacency_list[current_location].items():
                new_distance = current_distance + edge_weight

                # If we found a shorter path, update it.
                if new_distance < distances[neighbor]:
                    distances[neighbor] = new_distance
                    heapq.heappush(priority_queue, (new_distance, neighbor))

        return distances

    def to_dict(self):
        """Convert graph to a dictionary for JSON saving."""
        return self.adjacency_list

    @classmethod
    def from_dict(cls, data):
        """Create a Graph from a dictionary loaded from JSON."""
        graph = cls()
        # Ensure all locations exist.
        for location, neighbors in data.items():
            if location not in graph.adjacency_list:
                graph.adjacency_list[location] = {}
            for neighbor, distance in neighbors.items():
                if neighbor not in graph.adjacency_list:
                    graph.adjacency_list[neighbor] = {}
                # Store as float distance.
                graph.adjacency_list[location][neighbor] = float(distance)
        return graph
