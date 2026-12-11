"""
voter.py

This module manages voter records.

Data Structure Used:
- Dictionary keyed by voter_id.
  Example:
  {
    "V001": {
        "voter_id": "V001",
        "name": "Rahul Sharma",
        "location": "AreaA",
        "assigned_booth_id": None,
        "status": "Not Allocated"
    }
  }

Why this data structure?
- Dictionary provides fast lookup by voter ID (average O(1)).
- Easy to check for duplicate voter IDs.
- Easy to update allocation status after assignment.
- Simple to iterate over for display and reporting.
"""


class VoterManager:
    """Stores and manages voter information."""

    def __init__(self):
        # voters maps voter_id -> voter record dictionary.
        self.voters = {}

    def register_voter(self, voter_id, name, location, graph):
        """
        Register a new voter.

        Args:
            voter_id (str): Unique voter ID.
            name (str): Voter name.
            location (str): Voter's geographical location.
            graph (Graph): Graph used to validate that location exists.

        Returns:
            (bool, str): Success flag and message.
        """
        voter_id = voter_id.strip()
        name = name.strip()
        location = location.strip()

        if not voter_id:
            return False, "Voter ID cannot be empty."
        if not name:
            return False, "Voter name cannot be empty."
        if not location:
            return False, "Voter location cannot be empty."

        if voter_id in self.voters:
            return False, f"Duplicate voter ID '{voter_id}'. Voter already exists."

        if not graph.location_exists(location):
            return False, (
                f"Location '{location}' does not exist in the graph. "
                "Please add the location first."
            )

        self.voters[voter_id] = {
            "voter_id": voter_id,
            "name": name,
            "location": location,
            "assigned_booth_id": None,
            "status": "Not Allocated",
        }
        return True, f"Voter '{name}' ({voter_id}) registered successfully."

    def get_voter(self, voter_id):
        """Return a voter record by ID, or None if not found."""
        return self.voters.get(voter_id.strip())

    def search_voter(self, voter_id):
        """Search for a voter and print details."""
        voter = self.get_voter(voter_id)
        if voter is None:
            print(f"Voter with ID '{voter_id}' was not found.")
            return None

        print("\n--- Voter Details ---")
        print(f"  Voter ID      : {voter['voter_id']}")
        print(f"  Name          : {voter['name']}")
        print(f"  Location      : {voter['location']}")
        print(f"  Assigned Booth: {voter['assigned_booth_id']}")
        print(f"  Status        : {voter['status']}")
        return voter

    def display_voters(self):
        """Display all registered voters."""
        if not self.voters:
            print("No voters have been registered yet.")
            return

        print("\n--- Registered Voters ---")
        print(f"{'Voter ID':<12} {'Name':<20} {'Location':<15} {'Booth':<10} {'Status':<15}")
        print("-" * 75)
        for voter_id in sorted(self.voters.keys()):
            voter = self.voters[voter_id]
            booth = voter["assigned_booth_id"] if voter["assigned_booth_id"] else "-"
            print(
                f"{voter['voter_id']:<12} {voter['name']:<20} {voter['location']:<15} "
                f"{booth:<10} {voter['status']:<15}"
            )

    def display_allocation_details(self):
        """Display allocation details for all voters."""
        if not self.voters:
            print("No voters have been registered yet.")
            return

        print("\n--- Voter Allocation Details ---")
        print(f"{'Voter ID':<12} {'Name':<20} {'Location':<15} {'Assigned Booth':<15} {'Status':<15}")
        print("-" * 80)
        for voter_id in sorted(self.voters.keys()):
            voter = self.voters[voter_id]
            booth = voter["assigned_booth_id"] if voter["assigned_booth_id"] else "Not Assigned"
            print(
                f"{voter['voter_id']:<12} {voter['name']:<20} {voter['location']:<15} "
                f"{booth:<15} {voter['status']:<15}"
            )

    def mark_allocated(self, voter_id, booth_id):
        """Mark a voter as allocated to a booth."""
        voter = self.voters.get(voter_id)
        if voter is None:
            return False, "Voter not found."
        if voter["status"] == "Allocated":
            return False, "Voter is already allocated."
        voter["assigned_booth_id"] = booth_id
        voter["status"] = "Allocated"
        return True, "Voter allocation updated."

    def is_allocated(self, voter_id):
        """Check if a voter is already allocated."""
        voter = self.voters.get(voter_id)
        return voter is not None and voter["status"] == "Allocated"

    def count_allocated_to_booth(self, booth_id):
        """Count how many voters are allocated to a given booth."""
        count = 0
        for voter in self.voters.values():
            if voter["assigned_booth_id"] == booth_id:
                count += 1
        return count

    def to_list(self):
        """Convert voters to a list for JSON saving."""
        return [self.voters[k] for k in sorted(self.voters.keys())]

    def load_from_list(self, data):
        """Load voters from a list (from JSON)."""
        self.voters = {}
        for record in data:
            voter_id = str(record.get("voter_id", "")).strip()
            if not voter_id:
                continue
            self.voters[voter_id] = {
                "voter_id": voter_id,
                "name": str(record.get("name", "")).strip(),
                "location": str(record.get("location", "")).strip(),
                "assigned_booth_id": record.get("assigned_booth_id"),
                "status": record.get("status", "Not Allocated"),
            }
