"""
main.py

Polling Booth Allocator - Main Menu-Driven Program

This is the entry point of the project. It provides a command-line menu
for registering voters, adding booths, building the geographical graph,
allocating voters using Dijkstra's algorithm, and viewing reports.

How to run:
    python main.py
"""

import json
import os

from allocator import allocate_voter_to_nearest_booth, get_distance_to_booth
from booth import BoothManager
from graph import Graph
from voter import VoterManager


# Data file paths (optional persistence).
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
VOTERS_FILE = os.path.join(DATA_DIR, "voters.json")
BOOTHS_FILE = os.path.join(DATA_DIR, "booths.json")
LOCATIONS_FILE = os.path.join(DATA_DIR, "locations.json")


def ensure_data_dir():
    """Create the data directory if it does not exist."""
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)


def load_data(graph, voter_manager, booth_manager):
    """Load saved data from JSON files if they exist."""
    ensure_data_dir()

    # Load graph locations and connections.
    if os.path.exists(LOCATIONS_FILE):
        try:
            with open(LOCATIONS_FILE, "r", encoding="utf-8") as file:
                data = json.load(file)
            loaded_graph = Graph.from_dict(data)
            graph.adjacency_list = loaded_graph.adjacency_list
        except (json.JSONDecodeError, OSError, ValueError) as error:
            print(f"Warning: Could not load locations data ({error}). Starting with empty graph.")

    # Load booths.
    if os.path.exists(BOOTHS_FILE):
        try:
            with open(BOOTHS_FILE, "r", encoding="utf-8") as file:
                data = json.load(file)
            if isinstance(data, list):
                booth_manager.load_from_list(data)
        except (json.JSONDecodeError, OSError, ValueError) as error:
            print(f"Warning: Could not load booth data ({error}). Starting with no booths.")

    # Load voters.
    if os.path.exists(VOTERS_FILE):
        try:
            with open(VOTERS_FILE, "r", encoding="utf-8") as file:
                data = json.load(file)
            if isinstance(data, list):
                voter_manager.load_from_list(data)
        except (json.JSONDecodeError, OSError, ValueError) as error:
            print(f"Warning: Could not load voter data ({error}). Starting with no voters.")


def save_data(graph, voter_manager, booth_manager):
    """Save current data to JSON files."""
    ensure_data_dir()
    try:
        with open(LOCATIONS_FILE, "w", encoding="utf-8") as file:
            json.dump(graph.to_dict(), file, indent=4)

        with open(BOOTHS_FILE, "w", encoding="utf-8") as file:
            json.dump(booth_manager.to_list(), file, indent=4)

        with open(VOTERS_FILE, "w", encoding="utf-8") as file:
            json.dump(voter_manager.to_list(), file, indent=4)

        print("Data saved successfully.")
    except OSError as error:
        print(f"Error saving data: {error}")


def input_non_negative_float(prompt):
    """Safely read a non-negative float value from the user."""
    value_text = input(prompt).strip()
    if value_text == "":
        raise ValueError("Input cannot be empty.")
    value = float(value_text)
    if value < 0:
        raise ValueError("Value cannot be negative.")
    return value


def input_positive_int(prompt):
    """Safely read a positive integer value from the user."""
    value_text = input(prompt).strip()
    if value_text == "":
        raise ValueError("Input cannot be empty.")
    value = int(value_text)
    if value <= 0:
        raise ValueError("Value must be greater than zero.")
    return value


def display_menu():
    """Print the main menu."""
    print("\n" + "=" * 60)
    print("          POLLING BOOTH ALLOCATOR SYSTEM")
    print("=" * 60)
    print("1.  Register a new voter")
    print("2.  Add a polling booth")
    print("3.  Add geographical locations")
    print("4.  Add connections between geographical locations with distances")
    print("5.  Display all registered voters")
    print("6.  Display all polling booths")
    print("7.  Display remaining capacity of every booth")
    print("8.  Allocate a voter to the nearest available polling booth")
    print("9.  Display the shortest distance to the selected booth")
    print("10. Update booth capacity after allocation")
    print("11. Search for a voter using voter ID")
    print("12. Display all voter allocation details")
    print("13. Display the geographical graph")
    print("14. Display the total voters assigned to each booth")
    print("15. Exit the application")
    print("=" * 60)


def handle_register_voter(voter_manager, graph):
    """Handle menu option 1."""
    print("\n--- Register New Voter ---")
    voter_id = input("Enter Voter ID: ").strip()
    name = input("Enter Voter Name: ").strip()
    location = input("Enter Voter Location: ").strip()

    success, message = voter_manager.register_voter(voter_id, name, location, graph)
    print(message)


def handle_add_booth(booth_manager, graph):
    """Handle menu option 2."""
    print("\n--- Add Polling Booth ---")
    booth_id = input("Enter Booth ID: ").strip()
    name = input("Enter Booth Name: ").strip()
    location = input("Enter Booth Location: ").strip()

    try:
        max_capacity = input_positive_int("Enter Maximum Capacity: ")
    except ValueError as error:
        print(f"Invalid capacity: {error}")
        return

    success, message = booth_manager.add_booth(
        booth_id, name, location, max_capacity, graph
    )
    print(message)


def handle_add_location(graph):
    """Handle menu option 3."""
    print("\n--- Add Geographical Location ---")
    location = input("Enter Location Name: ").strip()
    success, message = graph.add_location(location)
    print(message)


def handle_add_connection(graph):
    """Handle menu option 4."""
    print("\n--- Add Connection Between Locations ---")
    source = input("Enter Source Location: ").strip()
    destination = input("Enter Destination Location: ").strip()

    try:
        distance = input_non_negative_float("Enter Distance in km: ")
    except ValueError as error:
        print(f"Invalid distance: {error}")
        return

    success, message = graph.add_connection(source, destination, distance)
    print(message)


def handle_allocate_voter(voter_manager, booth_manager, graph):
    """Handle menu option 8."""
    print("\n--- Allocate Voter to Nearest Available Booth ---")
    voter_id = input("Enter Voter ID to allocate: ").strip()

    success, message, details = allocate_voter_to_nearest_booth(
        voter_id, voter_manager, booth_manager, graph
    )
    print(message)

    if success and details:
        print("\nAllocation Summary:")
        print(f"  Voter         : {details['voter_name']} ({details['voter_id']})")
        print(f"  Voter Location: {details['voter_location']}")
        print(f"  Booth         : {details['booth_name']} ({details['booth_id']})")
        print(f"  Booth Location: {details['booth_location']}")
        print(f"  Distance      : {details['distance_km']} km")


def handle_show_distance(voter_manager, booth_manager, graph):
    """Handle menu option 9."""
    print("\n--- Shortest Distance to Selected Booth ---")
    voter_id = input("Enter Voter ID: ").strip()
    booth_id = input("Enter Booth ID: ").strip()

    voter = voter_manager.get_voter(voter_id)
    if voter is None:
        print(f"Voter with ID '{voter_id}' was not found.")
        return

    success, message, distance = get_distance_to_booth(
        graph, voter["location"], booth_manager, booth_id
    )
    print(message)

    if success:
        print(f"  Voter Location: {voter['location']}")
        print(f"  Booth ID      : {booth_id}")
        print(f"  Distance      : {distance} km")


def handle_update_booth_capacity(booth_manager):
    """Handle menu option 10."""
    print("\n--- Update Booth Capacity ---")
    print("Note: Capacity is automatically reduced during allocation (Option 8).")
    print("This option allows admin to update the maximum capacity of a booth.")
    booth_id = input("Enter Booth ID to update: ").strip()

    booth = booth_manager.get_booth(booth_id)
    if booth is None:
        print(f"Booth with ID '{booth_id}' was not found.")
        return

    print(f"Current max capacity : {booth['max_capacity']}")
    print(f"Allocated voters     : {booth['allocated_count']}")
    print(f"Remaining capacity   : {booth['remaining_capacity']}")

    try:
        new_capacity = input_positive_int("Enter new maximum capacity: ")
    except ValueError as error:
        print(f"Invalid capacity: {error}")
        return

    success, message = booth_manager.update_max_capacity(booth_id, new_capacity)
    print(message)


def main():
    """Run the menu-driven Polling Booth Allocator application."""
    graph = Graph()
    voter_manager = VoterManager()
    booth_manager = BoothManager()

    load_data(graph, voter_manager, booth_manager)

    print("Welcome to the Polling Booth Allocator!")
    print("Data files are loaded automatically if available.")

    while True:
        display_menu()
        choice = input("Enter your choice (1-15): ").strip()

        if choice == "1":
            handle_register_voter(voter_manager, graph)
            save_data(graph, voter_manager, booth_manager)

        elif choice == "2":
            handle_add_booth(booth_manager, graph)
            save_data(graph, voter_manager, booth_manager)

        elif choice == "3":
            handle_add_location(graph)
            save_data(graph, voter_manager, booth_manager)

        elif choice == "4":
            handle_add_connection(graph)
            save_data(graph, voter_manager, booth_manager)

        elif choice == "5":
            voter_manager.display_voters()

        elif choice == "6":
            booth_manager.display_booths()

        elif choice == "7":
            booth_manager.display_remaining_capacity()

        elif choice == "8":
            handle_allocate_voter(voter_manager, booth_manager, graph)
            save_data(graph, voter_manager, booth_manager)

        elif choice == "9":
            handle_show_distance(voter_manager, booth_manager, graph)

        elif choice == "10":
            handle_update_booth_capacity(booth_manager)
            save_data(graph, voter_manager, booth_manager)

        elif choice == "11":
            print("\n--- Search Voter ---")
            voter_id = input("Enter Voter ID to search: ").strip()
            voter_manager.search_voter(voter_id)

        elif choice == "12":
            voter_manager.display_allocation_details()

        elif choice == "13":
            graph.display_graph()

        elif choice == "14":
            booth_manager.display_total_assigned()

        elif choice == "15":
            save_data(graph, voter_manager, booth_manager)
            print("Exiting Polling Booth Allocator. Goodbye!")
            break

        else:
            print("Invalid choice. Please enter a number between 1 and 15.")


if __name__ == "__main__":
    main()
