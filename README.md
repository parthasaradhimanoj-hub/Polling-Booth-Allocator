# Polling Booth Allocator

A menu-driven Python application that allocates registered voters to the nearest available polling booth using graph-based shortest-path searching and booth capacity management.

## 1. One-Line Description
Automatically assigns voters to the nearest polling booth with available capacity using Dijkstra's Shortest Path Algorithm.

## 2. Problem Statement
During elections, assigning voters to appropriate polling booths manually can lead to overcrowding, inefficient allocation, and difficulty identifying nearby available booths. Manual allocation is slow, error-prone, and does not guarantee that a voter is sent to the nearest booth that still has space.

The proposed **Polling Booth Allocator** automates this process using graph-based shortest-path searching and capacity management.

## 3. Objectives
- Represent geographical locations and roads as a weighted graph.
- Register voters and polling booths with proper validation.
- Use Dijkstra's algorithm to find the shortest distance from a voter location to booth locations.
- Allocate each voter to the nearest booth that still has remaining capacity.
- Update booth capacity automatically after allocation.
- Handle real-world edge cases safely without crashing.
- Measure and analyze algorithm performance.

## 4. Features
- Menu-driven command-line interface (runs until Exit).
- Register new voters.
- Add polling booths with maximum capacity.
- Add geographical locations (graph nodes).
- Add road connections with distances (graph edges).
- Display voters, booths, remaining capacities, and allocation details.
- Allocate voter to nearest available booth using Dijkstra's algorithm.
- Show shortest distance to a selected booth.
- Update booth maximum capacity (admin correction) with validation.
- Search voter by voter ID.
- Display geographical graph (adjacency list).
- Display total voters assigned to each booth.
- JSON file persistence (`data/` folder) for voters, booths, and locations.
- Input validation and edge-case handling.
- Automated test cases and benchmark script.

## 5. Technology Used
- **Language:** Python 3
- **Data Structures:** Lists, dictionaries (hash maps), sets (conceptually via dict keys), adjacency list
- **Priority Queue:** Python `heapq` module (used as min-heap in Dijkstra)
- **Timing:** Python `time.perf_counter()`
- **Persistence:** JSON files (`json` module)
- **Interface:** Command Line (menu-driven)

**Not used:** C/C++, SQL, MySQL/SQLite/PostgreSQL, NetworkX, or any prebuilt shortest-path library.

## 6. Data Structures Used and Why

| Data Structure | Where Used | Why It Is Suitable |
|---|---|---|
| Dictionary of dictionaries (adjacency list) | Graph (`graph.adjacency_list`) | Fast lookup of locations/neighbors (average O(1)); stores only existing roads, which saves memory for sparse graphs; ideal for Dijkstra traversal. |
| Dictionary keyed by voter ID | Voter storage (`VoterManager.voters`) | Fast O(1) average lookup, easy duplicate ID check, easy status update. |
| Dictionary keyed by booth ID | Booth storage (`BoothManager.booths`) | Fast O(1) average lookup, easy capacity updates, easy scanning for available booths. |
| List | Display/sorting/JSON conversion | Simple ordered collection for printing tables and saving/loading records. |
| Min-heap (`heapq` list) | Dijkstra priority queue | Efficiently gives the next nearest unvisited node; push/pop in O(log V). |

## 7. Graph Representation
- **Vertices (nodes):** Geographical locations (e.g., AreaA, AreaB).
- **Edges:** Roads/connections between locations.
- **Edge weights:** Distances in kilometres (non-negative).
- **Type:** Undirected weighted graph (a road goes both ways).
- **Implementation:** Adjacency list using Python dictionary.

Example:
```python
{
  "A": {"B": 2.0, "D": 4.0},
  "B": {"A": 2.0, "C": 3.0},
  "C": {"B": 3.0},
  "D": {"A": 4.0}
}
```

## 8. Dijkstra's Algorithm Explanation

Dijkstra's algorithm finds the shortest distance from one source location to all other locations in a graph with non-negative edge weights.

### Step-by-step (simple)
1. **Input source:** Take the voter's geographical location as the source node.
2. **Initialize distances:** Set distance to source = 0 and distance to all other locations = infinity (`∞`).
3. **Use a min-heap:** Put `(0, source)` into a priority queue.
4. **Pick nearest node:** Remove the node with the smallest distance from the heap.
5. **Relax neighbors:** For each neighbor, calculate `new_distance = current_distance + edge_weight`.
6. **Update if shorter:** If `new_distance` is smaller than the known distance, update it and push into the heap.
7. **Repeat:** Continue until the heap is empty.
8. **Check booths:** Look at polling booths that still have remaining capacity.
9. **Select nearest booth:** Choose the reachable booth with minimum shortest distance.
10. **Tie-breaker:** If two booths have the same distance, choose the smaller booth ID (deterministic rule).
11. **Allocate:** Assign voter to that booth and reduce remaining capacity.

### Why manual implementation?
The project implements Dijkstra manually to demonstrate DSA understanding. `heapq` is used only as a priority queue data structure, not as a shortest-path solver.

### Simple Example
Graph:
- A-B = 2 km
- B-C = 3 km
- A-D = 4 km

Booths:
- B1 at B (capacity 1)
- B2 at C (capacity 2)

Voter V1 is at A:
- Distances from A: A=0, B=2, C=5, D=4
- Available booths: B1 (2 km), B2 (5 km)
- Nearest available booth = B1
- Allocate V1 -> B1, B1 remaining becomes 0

If V2 is also at A:
- B1 is full (remaining 0), so next nearest available is B2 (5 km)
- Allocate V2 -> B2

## 9. Pseudocode

```text
FUNCTION DIJKSTRA(graph, source):
    FOR each node in graph:
        distance[node] = INFINITY
    distance[source] = 0

    CREATE min-heap priority_queue
    PUSH (0, source) into priority_queue

    WHILE priority_queue is not empty:
        (current_distance, current_node) = POP_MIN(priority_queue)

        IF current_distance > distance[current_node]:
            CONTINUE

        FOR each (neighbor, weight) in graph.neighbors(current_node):
            new_distance = current_distance + weight
            IF new_distance < distance[neighbor]:
                distance[neighbor] = new_distance
                PUSH (new_distance, neighbor) into priority_queue

    RETURN distance


FUNCTION ALLOCATE_VOTER(voter_id):
    voter = FIND_VOTER(voter_id)
    IF voter not found: RETURN error
    IF voter already allocated: RETURN error

    distances = DIJKSTRA(graph, voter.location)

    best_booth = NULL
    best_distance = INFINITY

    FOR each booth in booths:
        IF booth.remaining_capacity <= 0:
            CONTINUE
        d = distances[booth.location]
        IF d == INFINITY:
            CONTINUE
        IF best_booth is NULL OR d < best_distance OR
           (d == best_distance AND booth.id < best_booth.id):
            best_booth = booth
            best_distance = d

    IF best_booth is NULL:
        RETURN "No available/reachable booth"

    best_booth.allocated_count += 1
    best_booth.remaining_capacity -= 1
    voter.assigned_booth_id = best_booth.id
    voter.status = "Allocated"
    RETURN success
```

## 10. System Workflow
1. Admin adds locations.
2. Admin adds connections/distances between locations.
3. Admin adds polling booths (location + max capacity).
4. Admin registers voters (with location).
5. Admin selects "Allocate voter".
6. System runs Dijkstra from voter location.
7. System picks nearest reachable booth with remaining capacity.
8. System updates voter status and booth remaining capacity.
9. Admin can view reports, search voters, and inspect graph.

## 11. Installation Instructions
### Prerequisites
- Python 3.10+ (tested with Python 3.12)

### Steps
1. Download/clone the project folder.
2. Open terminal in the project directory:
   ```bash
   cd Polling-Booth-Allocator
   ```
3. (Optional) No external dependencies are required for the core app.
   - `heapq`, `json`, `time`, `os` are Python standard libraries.
   - `matplotlib` is **not required** (graph is shown as text adjacency list).

## 12. Execution Instructions
### Run the main CLI application
`ash
cd Polling-Booth-Allocator
python main.py
`

### Run the Streamlit frontend
`ash
cd Polling-Booth-Allocator
python -m streamlit run streamlit_app.py
`
Then open the local URL shown in the terminal (usually http://localhost:8501).

### (Legacy heading)
```bash
python main.py
```

### Run automated test cases
```bash
python test_cases.py
```

### Run benchmark
```bash
python benchmark.py
```

## 13. Sample Input and Output

### Sample Input (menu-driven)
```text
3 -> Add location A
3 -> Add location B
3 -> Add location C
3 -> Add location D
4 -> Add connection A-B distance 2
4 -> Add connection B-C distance 3
4 -> Add connection A-D distance 4
2 -> Add booth B1, City School, location B, capacity 2
2 -> Add booth B2, Community Hall, location C, capacity 1
1 -> Register voter V1, Rahul, location A
1 -> Register voter V2, Priya, location D
8 -> Allocate V1
8 -> Allocate V2
12 -> Display all voter allocation details
14 -> Display total voters assigned to each booth
```

### Sample Output (actual run excerpt)
```text
--- Allocate Voter to Nearest Available Booth ---
Enter Voter ID to allocate: Voter 'Rahul' (V1) allocated to booth 'City School' (B1) at location 'B'. Shortest distance: 2.0 km. Remaining capacity: 1.

Allocation Summary:
  Voter         : Rahul (V1)
  Voter Location: A
  Booth         : City School (B1)
  Booth Location: B
  Distance      : 2.0 km

--- Voter Allocation Details ---
Voter ID     Name                 Location        Assigned Booth  Status
--------------------------------------------------------------------------------
V1           Rahul                A               B1              Allocated
V2           Priya                D               B1              Allocated

--- Total Voters Assigned to Each Booth ---
Booth ID   Name                      Location        Total Assigned
--------------------------------------------------------------------
B1         City School               B               2
B2         Community Hall            C               0
```

A full captured terminal run is saved in `screenshots/sample_run_output.txt`.

## 14. Complexity Analysis

### Operation-wise Complexity

| Operation | Time Complexity | Space Complexity | Explanation |
|---|---:|---:|---|
| Voter registration | O(1) average | O(1) | Dictionary insert and duplicate check by key. |
| Booth registration | O(1) average | O(1) | Dictionary insert and duplicate check by key. |
| Add graph location | O(1) average | O(1) | Add one key to adjacency dictionary. |
| Add graph connection | O(1) average | O(1) | Update two neighbor dictionary entries. |
| Display voters/booths | O(n log n) for sorted display | O(n) | Sorting IDs for stable readable output; printing is linear. |
| Search voter by ID | O(1) average | O(1) | Dictionary lookup by voter ID. |
| Dijkstra's algorithm | O((V + E) log V) | O(V + E) | Binary min-heap with adjacency list; V=locations, E=connections. |
| Find nearest available booth | O(B) | O(1) | Scan all booths once after Dijkstra computes distances. |
| Allocate voter (overall) | O((V + E) log V + B) | O(V + E) | Dijkstra + one pass over booths + O(1) updates. |
| Update booth capacity | O(1) average | O(1) | Direct dictionary update. |

Where:
- `V` = number of geographical locations
- `E` = number of connections
- `B` = number of polling booths
- `n` = number of records being displayed

## 15. Test Cases

Automated tests were executed using `python test_cases.py`.

| No. | Scenario | Input | Expected Output | Actual Output | Status |
|---:|---|---|---|---|---|
| 1 | Normal voter allocation | Voter V1 at A; booths at B(cap2), E(cap2) | success=True, booth=B1, distance=2.0 | success=True, booth=B1, distance=2.0 | PASS |
| 2 | Nearest booth full | V1 fills B1(cap1) at B; V2 at A needs booth | V2 allocated to next nearest booth B2 (distance 5.0) | success=True, booth=B2, distance=5.0, B1_remaining=0 | PASS |
| 3 | All booths full | Both booths capacity 1 already used; allocate V3 | success=False with no available capacity message | success=False, message=Allocation failed: No polling booths have available capacity. | PASS |
| 4 | Disconnected geographical location | Voter at isolated 'Island'; booth at B | success=False with no reachable booth message | success=False, message=Allocation failed: No available polling booth is reachable from the voter's location. The location may be disconnected from booth locations. | PASS |
| 5 | Duplicate voter ID | Register V1 twice | first=True, second=False, duplicate ID message | first=True, second=False, message=Duplicate voter ID 'V1'. Voter already exists. | PASS |
| 6 | Equal-distance polling booths | Voter at X; B1 at Y (3km), B2 at Z (3km) | success=True, booth=B1, distance=3.0 (tie-breaker) | success=True, booth=B1, distance=3.0 | PASS |
| 7 | Booth capacity boundary | Booth B1 capacity=1; allocate V1 then V2 | first=True, second=False, remaining=0, allocated=1 | first=True, second=False, remaining=0, allocated=1 | PASS |

**Result:** 7/7 passed.

## 16. Benchmark Results

Benchmarks were executed using `python benchmark.py` (real run).  
`n` = number of geographical locations (graph nodes). Dataset generation was excluded from timing.

| n (Locations) | Booths | Avg Time (s) | Min (s) | Max (s) |
|---:|---:|---:|---:|---:|
| 1,000 | 50 | 0.002520 | 0.002243 | 0.003045 |
| 10,000 | 500 | 0.045538 | 0.043250 | 0.049462 |
| 100,000 | 5000 | 1.080380 | 1.057484 | 1.101697 |

**Detailed runs (seconds):**
- n=1,000: 0.002630, 0.002353, 0.002328, 0.002243, 0.003045
- n=10,000: 0.044315, 0.044449, 0.043250, 0.049462, 0.046213
- n=100,000: 1.057484, 1.101697, 1.080711, 1.083406, 1.078601

### Theoretical vs Practical
- Theoretical Dijkstra time: **O((V + E) log V)**.
- As `n` grows 10x (1,000 -> 10,000 -> 100,000), measured time also grows roughly in line with `n log n` (plus overhead).
- Practical time is affected by Python interpreter overhead, heap operations in Python, memory allocation, garbage collection, CPU cache, and OS scheduling.
- For this reason, measured values are not exactly proportional to the theoretical formula but follow the expected growth trend.

## 17. Screenshots
- `screenshots/sample_run_output.txt` contains a real captured terminal run of the application.
- For classroom submission, capture live terminal screenshots (Windows Snipping Tool / `Win + Shift + S`) while running:
  - `python main.py`
  - `python test_cases.py`
  - `python benchmark.py`

> Note: Screenshots are not fabricated in this repository. The provided sample run file is actual program output.

## 18. Challenges and Solutions

| Challenge | Solution |
|---|---|
| Choosing nearest booth only by distance can pick a full booth | After Dijkstra, filtered booths by `remaining_capacity > 0` and selected next nearest available booth. |
| Equal-distance booths could produce inconsistent results | Added deterministic tie-breaker (smallest booth ID). |
| Invalid input could crash the menu | Added input validation, `try/except` for numeric inputs, and safe checks for empty/invalid IDs. |
| Graph may be disconnected | Dijkstra leaves unreachable nodes at infinity; allocation reports unreachable booths clearly. |
| Capacity updates could become inconsistent | Centralized capacity update in `BoothManager.allocate_one_seat()` and recalculated remaining capacity on load. |
| Large benchmark graph generation/measurement confusion | Kept dataset generation outside timed section and used `time.perf_counter()` with repeated runs. |

## 19. Learning Outcomes
- Understood how graphs model real-world location networks.
- Implemented Dijkstra's shortest path algorithm manually.
- Learned how priority queues (`heapq`) improve shortest-path performance.
- Practiced modular Python design and input validation.
- Learned to test edge cases and measure actual performance.

## 20. Team Member Details
> Replace the placeholders below with your actual team details before submission.

| Name | Roll No. | Role / Contribution |
|---|---|---|
| [Student Name 1] | [Roll No.] | Implementation / Testing |
| [Student Name 2] | [Roll No.] | Documentation / Report |
| [Student Name 3] | [Roll No.] | Design / Presentation |

## Project Structure
```text
Polling-Booth-Allocator/
│
├── main.py              # Menu-driven CLI entry point
├── graph.py             # Graph (adjacency list) + manual Dijkstra
├── voter.py             # Voter registration/search/display
├── booth.py             # Booth management and capacity updates
├── allocator.py         # Nearest-available-booth allocation logic
├── benchmark.py         # Synthetic data + performance measurement
├── test_cases.py        # Automated test cases
│
├── data/
│   ├── voters.json      # Saved voter records
│   ├── booths.json      # Saved booth records
│   └── locations.json   # Saved graph data
│
├── screenshots/
│   └── sample_run_output.txt  # Actual captured run output
│
├── README.md
└── report.pdf
```
