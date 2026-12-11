"""
allocator.py

This module contains the allocation logic for assigning voters to the nearest
available polling booth.

Core DSA Algorithm Used:
- Dijkstra's Shortest Path Algorithm (implemented manually in graph.py)

Why Dijkstra's algorithm?
- The geographical map is a weighted graph where edge weights are distances.
- Dijkstra's algorithm efficiently finds the shortest distance from one source
  location to all other locations when all edge weights are non-negative.
- After getting shortest distances, we can select the nearest booth that still
  has available capacity.
"""


def find_nearest_available_booth(graph, voter_location, booth_manager):
    """
    Find the nearest polling booth that has remaining capacity.

    Steps:
    1. Run Dijkstra's algorithm from the voter's location.
    2. Look at all booths with remaining capacity.
    3. Pick the booth with the smallest shortest-path distance.
    4. If distances are equal, use booth ID as a deterministic tie-breaker.

    Args:
        graph (Graph): The geographical graph.
        voter_location (str): The voter's location (source node).
        booth_manager (BoothManager): Manager containing booth records.

    Returns:
        tuple: (selected_booth, distance, distances_dict, message)
            - selected_booth: booth dictionary or None
            - distance: shortest distance to selected booth or None
            - distances_dict: distances from source to all locations
            - message: explanation string
    """
    if not graph.location_exists(voter_location):
        return None, None, {}, (
            f"Voter location '{voter_location}' does not exist in the graph."
        )

    # Step 1: Compute shortest distances from voter's location.
    distances = graph.dijkstra(voter_location)

    # Step 2: Filter booths that still have capacity.
    available_booths = booth_manager.get_available_booths()
    if not available_booths:
        return None, None, distances, "No polling booths have available capacity."

    # Step 3: Find nearest reachable available booth.
    best_booth = None
    best_distance = float("inf")

    for booth in available_booths:
        booth_location = booth["location"]
        # If booth location is missing from distances, treat as unreachable.
        distance_to_booth = distances.get(booth_location, float("inf"))

        if distance_to_booth == float("inf"):
            # Booth exists but cannot be reached from voter location.
            continue

        # Tie-breaking rule:
        # 1. Smaller distance is better.
        # 2. If distance is same, smaller booth_id (alphabetical) is chosen.
        if (
            best_booth is None
            or distance_to_booth < best_distance
            or (
                distance_to_booth == best_distance
                and booth["booth_id"] < best_booth["booth_id"]
            )
        ):
            best_booth = booth
            best_distance = distance_to_booth

    if best_booth is None:
        return None, None, distances, (
            "No available polling booth is reachable from the voter's location. "
            "The location may be disconnected from booth locations."
        )

    return best_booth, best_distance, distances, "Nearest available booth found."


def allocate_voter_to_nearest_booth(voter_id, voter_manager, booth_manager, graph):
    """
    Allocate a voter to the nearest available polling booth.

    This function:
    - Validates the voter.
    - Ensures the voter is not already allocated.
    - Uses Dijkstra's algorithm to find nearest available booth.
    - Updates booth capacity and voter allocation status.

    Returns:
        tuple: (success, message, details_dict)
    """
    voter = voter_manager.get_voter(voter_id)
    if voter is None:
        return False, f"Voter with ID '{voter_id}' was not found.", None

    if voter_manager.is_allocated(voter_id):
        assigned = voter.get("assigned_booth_id")
        return False, (
            f"Voter '{voter_id}' is already allocated to booth '{assigned}'."
        ), None

    if not booth_manager.booths:
        return False, "No polling booths are available. Please add booths first.", None

    booth, distance, _, message = find_nearest_available_booth(
        graph, voter["location"], booth_manager
    )

    if booth is None:
        # Message explains why (full/disconnected/no capacity).
        return False, f"Allocation failed: {message}", None

    # Update booth capacity first.
    success, capacity_message = booth_manager.allocate_one_seat(booth["booth_id"])
    if not success:
        return False, f"Allocation failed: {capacity_message}", None

    # Mark voter as allocated.
    voter_manager.mark_allocated(voter_id, booth["booth_id"])

    details = {
        "voter_id": voter["voter_id"],
        "voter_name": voter["name"],
        "voter_location": voter["location"],
        "booth_id": booth["booth_id"],
        "booth_name": booth["name"],
        "booth_location": booth["location"],
        "distance_km": distance,
    }

    success_message = (
        f"Voter '{voter['name']}' ({voter_id}) allocated to "
        f"booth '{booth['name']}' ({booth['booth_id']}) at location "
        f"'{booth['location']}'. Shortest distance: {distance} km. "
        f"Remaining capacity: {booth_manager.get_booth(booth['booth_id'])['remaining_capacity']}."
    )
    return True, success_message, details


def get_distance_to_booth(graph, source_location, booth_manager, booth_id):
    """
    Calculate shortest distance from a source location to a selected booth.

    This is used by menu option 9.

    Returns:
        tuple: (success, message, distance)
    """
    booth = booth_manager.get_booth(booth_id)
    if booth is None:
        return False, f"Booth with ID '{booth_id}' was not found.", None

    if not graph.location_exists(source_location):
        return False, f"Source location '{source_location}' does not exist in the graph.", None

    if not graph.location_exists(booth["location"]):
        return False, f"Booth location '{booth['location']}' does not exist in the graph.", None

    distances = graph.dijkstra(source_location)
    distance = distances.get(booth["location"], float("inf"))

    if distance == float("inf"):
        return False, (
            f"Booth '{booth_id}' at location '{booth['location']}' is not reachable "
            f"from '{source_location}'."
        ), None

    return True, (
        f"Shortest distance from '{source_location}' to booth '{booth_id}' "
        f"({booth['name']}, location '{booth['location']}') is {distance} km."
    ), distance
