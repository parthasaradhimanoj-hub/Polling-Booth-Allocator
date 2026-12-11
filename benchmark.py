"""
benchmark.py

This module measures the actual running time of the allocation algorithm.

What is measured?
- Dijkstra's shortest-path calculation from a voter location.
- Selection of the nearest available polling booth.

What does n represent?
- n = number of geographical locations (nodes) in the graph.

How benchmarking is done:
1. Generate a synthetic graph with n locations and random connections.
2. Generate synthetic polling booth records.
3. Run Dijkstra's algorithm and nearest-booth selection multiple times.
4. Measure time using time.perf_counter().
5. Calculate average execution time.

Note:
- Dataset generation is done outside the timed section.
- Results depend on machine speed, Python version, and system load.
"""

import random
import time

from allocator import find_nearest_available_booth
from booth import BoothManager
from graph import Graph


def generate_synthetic_graph(num_locations, edges_per_node=3, seed=42):
    """
    Generate a synthetic connected graph.

    Args:
        num_locations (int): Number of locations (nodes).
        edges_per_node (int): Approximate number of extra edges per node.
        seed (int): Random seed for reproducibility.

    Returns:
        Graph: Generated graph.
    """
    rng = random.Random(seed)
    graph = Graph()

    # Create locations named Loc_0, Loc_1, ..., Loc_n-1.
    for i in range(num_locations):
        graph.add_location(f"Loc_{i}")

    # Create a base chain to keep the graph mostly connected.
    for i in range(num_locations - 1):
        distance = rng.randint(1, 20)
        graph.add_connection(f"Loc_{i}", f"Loc_{i + 1}", distance)

    # Add extra random edges to make the graph more realistic.
    total_extra_edges = num_locations * edges_per_node
    for _ in range(total_extra_edges):
        a = rng.randint(0, num_locations - 1)
        b = rng.randint(0, num_locations - 1)
        if a == b:
            continue
        source = f"Loc_{a}"
        destination = f"Loc_{b}"
        # Avoid adding duplicate edge; add_connection will overwrite but that's fine.
        if destination not in graph.adjacency_list[source]:
            distance = rng.randint(1, 50)
            graph.add_connection(source, destination, distance)

    return graph


def generate_synthetic_booths(graph, num_booths=50, capacity=100, seed=42):
    """
    Generate synthetic polling booths placed at random graph locations.

    Args:
        graph (Graph): Graph containing locations.
        num_booths (int): Number of booths to create.
        capacity (int): Capacity for each booth.
        seed (int): Random seed.

    Returns:
        BoothManager: Manager with generated booths.
    """
    rng = random.Random(seed + 1)
    booth_manager = BoothManager()
    locations = graph.get_locations()

    if not locations:
        return booth_manager

    # Pick booth locations (allow repeats? no, different booths can be at different
    # locations; if fewer locations than booths, reuse locations is possible but
    # here we just pick random locations).
    for i in range(num_booths):
        booth_id = f"B{i + 1}"
        booth_name = f"Booth_{i + 1}"
        location = locations[rng.randint(0, len(locations) - 1)]
        booth_manager.add_booth(booth_id, booth_name, location, capacity, graph)

    return booth_manager


def measure_allocation_time(graph, booth_manager, source_location, repeats=5):
    """
    Measure average execution time for Dijkstra + nearest booth selection.

    Args:
        graph (Graph): Synthetic graph.
        booth_manager (BoothManager): Synthetic booths.
        source_location (str): Source location for Dijkstra.
        repeats (int): Number of repeated measurements.

    Returns:
        list: Individual run times in seconds.
    """
    times = []

    for _ in range(repeats):
        start = time.perf_counter()

        # Timed operation: Dijkstra + booth selection.
        _booth, _distance, _distances, _message = find_nearest_available_booth(
            graph, source_location, booth_manager
        )

        end = time.perf_counter()
        times.append(end - start)

    return times


def run_benchmarks():
    """Run benchmarks for required dataset sizes and print results."""
    sizes = [1000, 10000, 100000]
    repeats = 5
    results = []

    print("=" * 78)
    print("POLLING BOOTH ALLOCATOR - BENCHMARK RESULTS")
    print("=" * 78)
    print("What is measured: Dijkstra's algorithm + nearest available booth selection")
    print("n = number of geographical locations (graph nodes)")
    print("Each graph also has extra edges to simulate roads.")
    print("Dataset generation is NOT included in measured time.")
    print(f"Each size is measured {repeats} times and averaged.\n")

    for n in sizes:
        print(f"Preparing synthetic dataset for n = {n}...")

        # Dataset generation (not timed).
        graph = generate_synthetic_graph(num_locations=n, edges_per_node=3, seed=42)
        booth_count = max(10, n // 20)  # proportional number of booths
        booth_manager = generate_synthetic_booths(graph, num_booths=booth_count, capacity=100, seed=42)
        source_location = "Loc_0"

        print(f"  Locations: {len(graph.get_locations())}")
        print(f"  Booths   : {len(booth_manager.booths)}")
        print(f"  Running {repeats} timed measurements...")

        times = measure_allocation_time(graph, booth_manager, source_location, repeats=repeats)
        average_time = sum(times) / len(times)
        min_time = min(times)
        max_time = max(times)

        results.append(
            {
                "n": n,
                "locations": len(graph.get_locations()),
                "booths": len(booth_manager.booths),
                "runs_seconds": times,
                "average_seconds": average_time,
                "min_seconds": min_time,
                "max_seconds": max_time,
            }
        )

        print(f"  Average time: {average_time:.6f} seconds\n")

    # Print summary table.
    print("\nBenchmark Summary Table")
    print("-" * 78)
    print(f"{'n (Locations)':<15} {'Booths':<10} {'Avg Time (s)':<15} {'Min (s)':<15} {'Max (s)':<15}")
    print("-" * 78)
    for result in results:
        print(
            f"{result['n']:<15} {result['booths']:<10} "
            f"{result['average_seconds']:<15.6f} {result['min_seconds']:<15.6f} "
            f"{result['max_seconds']:<15.6f}"
        )
    print("-" * 78)

    print("\nDetailed Runs (seconds):")
    for result in results:
        runs_text = ", ".join(f"{t:.6f}" for t in result["runs_seconds"])
        print(f"  n={result['n']}: {runs_text}")

    print("\nTheoretical Complexity (Dijkstra with binary min-heap / adjacency list):")
    print("  Time  : O((V + E) log V)")
    print("  Space : O(V + E)")
    print("  V = number of locations, E = number of connections")
    print("\nNote: Actual time may differ from theory due to Python overhead,")
    print("memory allocation, CPU caching, OS scheduling, and garbage collection.")

    return results


if __name__ == "__main__":
    run_benchmarks()
