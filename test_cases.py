"""
test_cases.py

This module contains automated test cases for the Polling Booth Allocator.

Run this file directly:
    python test_cases.py

It executes the required test scenarios and prints actual results.
"""

from allocator import allocate_voter_to_nearest_booth
from booth import BoothManager
from graph import Graph
from voter import VoterManager


def build_basic_graph():
    """
    Build a small graph used by many tests.

    Graph layout (distances in km):

        A ---2--- B ---2--- C
        |                   |
        5                   1
        |                   |
        D --------4-------- E

    This graph is connected and easy to reason about.
    """
    graph = Graph()
    for location in ["A", "B", "C", "D", "E"]:
        graph.add_location(location)

    graph.add_connection("A", "B", 2)
    graph.add_connection("B", "C", 2)
    graph.add_connection("A", "D", 5)
    graph.add_connection("C", "E", 1)
    graph.add_connection("D", "E", 4)
    return graph


def run_test(test_number, scenario, input_text, expected, actual, passed):
    """Print and return a test result record."""
    status = "PASS" if passed else "FAIL"
    result = {
        "test_number": test_number,
        "scenario": scenario,
        "input": input_text,
        "expected": expected,
        "actual": actual,
        "status": status,
    }

    print(f"\nTest Case {test_number}: {scenario}")
    print(f"  Input          : {input_text}")
    print(f"  Expected Output: {expected}")
    print(f"  Actual Output  : {actual}")
    print(f"  Status         : {status}")
    return result


def test_1_normal_allocation():
    """Normal voter allocation to nearest available booth."""
    graph = build_basic_graph()
    voter_manager = VoterManager()
    booth_manager = BoothManager()

    booth_manager.add_booth("B1", "Booth B", "B", 2, graph)
    booth_manager.add_booth("B2", "Booth E", "E", 2, graph)
    voter_manager.register_voter("V1", "Asha", "A", graph)

    success, message, details = allocate_voter_to_nearest_booth(
        "V1", voter_manager, booth_manager, graph
    )

    actual = (
        f"success={success}, booth={details['booth_id'] if details else None}, "
        f"distance={details['distance_km'] if details else None}"
    )
    expected = "success=True, booth=B1, distance=2.0 (nearest booth from A is B)"
    passed = success and details is not None and details["booth_id"] == "B1" and details["distance_km"] == 2.0
    return run_test(1, "Normal voter allocation", "Voter V1 at A; booths at B(cap2), E(cap2)", expected, actual, passed)


def test_2_nearest_booth_full():
    """Nearest booth is full, so allocate to next nearest available booth."""
    graph = build_basic_graph()
    voter_manager = VoterManager()
    booth_manager = BoothManager()

    booth_manager.add_booth("B1", "Booth B", "B", 1, graph)  # nearest but full after 1
    booth_manager.add_booth("B2", "Booth E", "E", 2, graph)

    voter_manager.register_voter("V1", "Asha", "A", graph)
    voter_manager.register_voter("V2", "Ravi", "A", graph)

    allocate_voter_to_nearest_booth("V1", voter_manager, booth_manager, graph)  # fills B1
    success, message, details = allocate_voter_to_nearest_booth(
        "V2", voter_manager, booth_manager, graph
    )

    actual = (
        f"success={success}, booth={details['booth_id'] if details else None}, "
        f"distance={details['distance_km'] if details else None}, B1_remaining={booth_manager.get_booth('B1')['remaining_capacity']}"
    )
    expected = "V2 allocated to next nearest booth B2 (distance 5.0) because B1 is full"
    passed = (
        success
        and details is not None
        and details["booth_id"] == "B2"
        and details["distance_km"] == 5.0
        and booth_manager.get_booth("B1")["remaining_capacity"] == 0
    )
    return run_test(2, "Nearest booth full", "V1 fills B1(cap1) at B; V2 at A needs booth", expected, actual, passed)


def test_3_all_booths_full():
    """All booths are full, allocation should fail gracefully."""
    graph = build_basic_graph()
    voter_manager = VoterManager()
    booth_manager = BoothManager()

    booth_manager.add_booth("B1", "Booth B", "B", 1, graph)
    booth_manager.add_booth("B2", "Booth E", "E", 1, graph)
    voter_manager.register_voter("V1", "Asha", "A", graph)
    voter_manager.register_voter("V2", "Ravi", "C", graph)
    voter_manager.register_voter("V3", "Meera", "D", graph)

    allocate_voter_to_nearest_booth("V1", voter_manager, booth_manager, graph)
    allocate_voter_to_nearest_booth("V2", voter_manager, booth_manager, graph)
    success, message, details = allocate_voter_to_nearest_booth(
        "V3", voter_manager, booth_manager, graph
    )

    actual = f"success={success}, message={message}"
    expected = "success=False with message indicating no available capacity"
    passed = (not success) and ("No polling booths have available capacity" in message)
    return run_test(3, "All booths full", "Both booths capacity 1 already used; allocate V3", expected, actual, passed)


def test_4_disconnected_location():
    """Voter location is disconnected from all booth locations."""
    graph = build_basic_graph()
    voter_manager = VoterManager()
    booth_manager = BoothManager()

    # Add an isolated location with no connections.
    graph.add_location("Island")
    booth_manager.add_booth("B1", "Booth B", "B", 2, graph)
    voter_manager.register_voter("V1", "Asha", "Island", graph)

    success, message, details = allocate_voter_to_nearest_booth(
        "V1", voter_manager, booth_manager, graph
    )

    actual = f"success={success}, message={message}"
    expected = "success=False with message indicating no reachable available booth"
    passed = (not success) and ("not reachable" in message.lower() or "disconnected" in message.lower())
    return run_test(4, "Disconnected geographical location", "Voter at isolated 'Island'; booth at B", expected, actual, passed)


def test_5_duplicate_voter_id():
    """Registering same voter ID twice should be rejected."""
    graph = build_basic_graph()
    voter_manager = VoterManager()

    success1, msg1 = voter_manager.register_voter("V1", "Asha", "A", graph)
    success2, msg2 = voter_manager.register_voter("V1", "Another Name", "B", graph)

    actual = f"first={success1}, second={success2}, message={msg2}"
    expected = "first=True, second=False, duplicate voter ID message"
    passed = success1 is True and success2 is False and "Duplicate voter ID" in msg2
    return run_test(5, "Duplicate voter ID", "Register V1 twice", expected, actual, passed)


def test_6_equal_distance_booths():
    """Two booths at equal distance; deterministic tie-breaker should choose smaller booth ID."""
    graph = Graph()
    for location in ["X", "Y", "Z"]:
        graph.add_location(location)
    # X is equally close to Y and Z (distance 3).
    graph.add_connection("X", "Y", 3)
    graph.add_connection("X", "Z", 3)

    voter_manager = VoterManager()
    booth_manager = BoothManager()
    # Add B2 first to ensure selection is not based on insertion order.
    booth_manager.add_booth("B2", "Booth Z", "Z", 2, graph)
    booth_manager.add_booth("B1", "Booth Y", "Y", 2, graph)
    voter_manager.register_voter("V1", "Asha", "X", graph)

    success, message, details = allocate_voter_to_nearest_booth(
        "V1", voter_manager, booth_manager, graph
    )

    actual = (
        f"success={success}, booth={details['booth_id'] if details else None}, "
        f"distance={details['distance_km'] if details else None}"
    )
    expected = "success=True, booth=B1, distance=3.0 (tie broken by smaller booth ID)"
    passed = success and details is not None and details["booth_id"] == "B1" and details["distance_km"] == 3.0
    return run_test(6, "Equal-distance polling booths", "Voter at X; B1 at Y (3km), B2 at Z (3km)", expected, actual, passed)


def test_7_booth_capacity_boundary():
    """Booth with capacity 1 should accept one voter and reject next."""
    graph = build_basic_graph()
    voter_manager = VoterManager()
    booth_manager = BoothManager()

    booth_manager.add_booth("B1", "Booth B", "B", 1, graph)
    voter_manager.register_voter("V1", "Asha", "A", graph)
    voter_manager.register_voter("V2", "Ravi", "A", graph)

    success1, msg1, details1 = allocate_voter_to_nearest_booth(
        "V1", voter_manager, booth_manager, graph
    )
    success2, msg2, details2 = allocate_voter_to_nearest_booth(
        "V2", voter_manager, booth_manager, graph
    )
    booth = booth_manager.get_booth("B1")

    actual = (
        f"first={success1}, second={success2}, remaining={booth['remaining_capacity']}, "
        f"allocated={booth['allocated_count']}"
    )
    expected = "first=True, second=False (no other booth), remaining=0, allocated=1"
    passed = (
        success1 is True
        and success2 is False
        and booth["remaining_capacity"] == 0
        and booth["allocated_count"] == 1
    )
    return run_test(7, "Booth capacity boundary", "Booth B1 capacity=1; allocate V1 then V2", expected, actual, passed)


def run_all_tests():
    """Run all test cases and print summary."""
    print("=" * 78)
    print("POLLING BOOTH ALLOCATOR - TEST CASE RESULTS")
    print("=" * 78)

    tests = [
        test_1_normal_allocation,
        test_2_nearest_booth_full,
        test_3_all_booths_full,
        test_4_disconnected_location,
        test_5_duplicate_voter_id,
        test_6_equal_distance_booths,
        test_7_booth_capacity_boundary,
    ]

    results = []
    for test_func in tests:
        results.append(test_func())

    passed_count = sum(1 for r in results if r["status"] == "PASS")
    total = len(results)

    print("\n" + "=" * 78)
    print("TEST SUMMARY")
    print("=" * 78)
    print(f"{'No.':<5} {'Scenario':<45} {'Status':<8}")
    print("-" * 78)
    for result in results:
        print(f"{result['test_number']:<5} {result['scenario']:<45} {result['status']:<8}")
    print("-" * 78)
    print(f"Total: {total} | Passed: {passed_count} | Failed: {total - passed_count}")

    return results


if __name__ == "__main__":
    run_all_tests()
