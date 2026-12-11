"""
booth.py

This module manages polling booth records.

Data Structure Used:
- Dictionary keyed by booth_id.
  Example:
  {
    "B001": {
        "booth_id": "B001",
        "name": "City School Booth",
        "location": "AreaB",
        "max_capacity": 3,
        "allocated_count": 1,
        "remaining_capacity": 2
    }
  }

Why this data structure?
- Dictionary provides fast lookup by booth ID (average O(1)).
- Easy to check duplicate booth IDs.
- Easy to update remaining capacity after each allocation.
- Simple to scan all booths when finding the nearest available one.
"""


class BoothManager:
    """Stores and manages polling booth information."""

    def __init__(self):
        # booths maps booth_id -> booth record dictionary.
        self.booths = {}

    def add_booth(self, booth_id, name, location, max_capacity, graph):
        """
        Add a new polling booth.

        Args:
            booth_id (str): Unique booth ID.
            name (str): Booth name.
            location (str): Booth location (must exist in graph).
            max_capacity (int): Maximum number of voters booth can handle.
            graph (Graph): Graph used to validate location.

        Returns:
            (bool, str): Success flag and message.
        """
        booth_id = booth_id.strip()
        name = name.strip()
        location = location.strip()

        if not booth_id:
            return False, "Booth ID cannot be empty."
        if not name:
            return False, "Booth name cannot be empty."
        if not location:
            return False, "Booth location cannot be empty."

        if booth_id in self.booths:
            return False, f"Duplicate booth ID '{booth_id}'. Booth already exists."

        if not graph.location_exists(location):
            return False, (
                f"Location '{location}' does not exist in the graph. "
                "Please add the location first."
            )

        if not isinstance(max_capacity, int):
            return False, "Maximum capacity must be a whole number."

        if max_capacity <= 0:
            return False, "Maximum capacity must be greater than zero."

        self.booths[booth_id] = {
            "booth_id": booth_id,
            "name": name,
            "location": location,
            "max_capacity": max_capacity,
            "allocated_count": 0,
            "remaining_capacity": max_capacity,
        }
        return True, f"Polling booth '{name}' ({booth_id}) added successfully."

    def get_booth(self, booth_id):
        """Return a booth record by ID, or None if not found."""
        return self.booths.get(booth_id.strip())

    def display_booths(self):
        """Display all polling booths."""
        if not self.booths:
            print("No polling booths have been added yet.")
            return

        print("\n--- Polling Booths ---")
        print(
            f"{'Booth ID':<10} {'Name':<25} {'Location':<15} "
            f"{'Max':<8} {'Allocated':<10} {'Remaining':<10}"
        )
        print("-" * 82)
        for booth_id in sorted(self.booths.keys()):
            booth = self.booths[booth_id]
            print(
                f"{booth['booth_id']:<10} {booth['name']:<25} {booth['location']:<15} "
                f"{booth['max_capacity']:<8} {booth['allocated_count']:<10} "
                f"{booth['remaining_capacity']:<10}"
            )

    def display_remaining_capacity(self):
        """Display remaining capacity for every booth."""
        if not self.booths:
            print("No polling booths have been added yet.")
            return

        print("\n--- Remaining Booth Capacity ---")
        print(f"{'Booth ID':<10} {'Name':<25} {'Location':<15} {'Remaining Capacity':<18}")
        print("-" * 70)
        for booth_id in sorted(self.booths.keys()):
            booth = self.booths[booth_id]
            print(
                f"{booth['booth_id']:<10} {booth['name']:<25} "
                f"{booth['location']:<15} {booth['remaining_capacity']:<18}"
            )

    def display_total_assigned(self):
        """Display total voters assigned to each booth."""
        if not self.booths:
            print("No polling booths have been added yet.")
            return

        print("\n--- Total Voters Assigned to Each Booth ---")
        print(f"{'Booth ID':<10} {'Name':<25} {'Location':<15} {'Total Assigned':<15}")
        print("-" * 68)
        for booth_id in sorted(self.booths.keys()):
            booth = self.booths[booth_id]
            print(
                f"{booth['booth_id']:<10} {booth['name']:<25} "
                f"{booth['location']:<15} {booth['allocated_count']:<15}"
            )

    def has_available_booth(self):
        """Check if any booth has remaining capacity."""
        return any(booth["remaining_capacity"] > 0 for booth in self.booths.values())

    def allocate_one_seat(self, booth_id):
        """
        Reduce booth remaining capacity by 1 after allocation.

        Returns:
            (bool, str): Success flag and message.
        """
        booth = self.booths.get(booth_id)
        if booth is None:
            return False, "Booth not found."
        if booth["remaining_capacity"] <= 0:
            return False, "Booth is already full."

        booth["allocated_count"] += 1
        booth["remaining_capacity"] = booth["max_capacity"] - booth["allocated_count"]
        return True, "Booth capacity updated after allocation."

    def update_max_capacity(self, booth_id, new_max_capacity):
        """
        Update the maximum capacity of a booth (admin/manual update).

        The new max capacity cannot be less than the number of voters already
        allocated, because that would make existing allocations invalid.
        """
        booth = self.booths.get(booth_id)
        if booth is None:
            return False, "Booth not found."

        if not isinstance(new_max_capacity, int):
            return False, "Maximum capacity must be a whole number."
        if new_max_capacity <= 0:
            return False, "Maximum capacity must be greater than zero."
        if new_max_capacity < booth["allocated_count"]:
            return False, (
                f"New capacity cannot be less than already allocated voters "
                f"({booth['allocated_count']})."
            )

        booth["max_capacity"] = new_max_capacity
        booth["remaining_capacity"] = booth["max_capacity"] - booth["allocated_count"]
        return True, (
            f"Booth '{booth_id}' capacity updated. "
            f"Max: {booth['max_capacity']}, Remaining: {booth['remaining_capacity']}"
        )

    def get_available_booths(self):
        """Return a list of booths that still have capacity."""
        return [
            booth for booth in self.booths.values()
            if booth["remaining_capacity"] > 0
        ]

    def to_list(self):
        """Convert booths to a list for JSON saving."""
        return [self.booths[k] for k in sorted(self.booths.keys())]

    def load_from_list(self, data):
        """Load booths from a list (from JSON)."""
        self.booths = {}
        for record in data:
            booth_id = str(record.get("booth_id", "")).strip()
            if not booth_id:
                continue
            max_capacity = int(record.get("max_capacity", 0))
            allocated_count = int(record.get("allocated_count", 0))
            # Recalculate remaining capacity to keep data consistent.
            remaining = max_capacity - allocated_count
            self.booths[booth_id] = {
                "booth_id": booth_id,
                "name": str(record.get("name", "")).strip(),
                "location": str(record.get("location", "")).strip(),
                "max_capacity": max_capacity,
                "allocated_count": allocated_count,
                "remaining_capacity": remaining,
            }
