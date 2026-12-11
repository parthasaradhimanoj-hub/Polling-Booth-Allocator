"""
streamlit_app.py

Streamlit frontend for the Polling Booth Allocator project.

Run with:
    python -m streamlit run streamlit_app.py

This UI uses the same core Python modules:
- graph.py      (Graph + manual Dijkstra)
- voter.py      (VoterManager)
- booth.py      (BoothManager)
- allocator.py  (allocation logic)
"""

import json
import os

import pandas as pd
import streamlit as st

from allocator import allocate_voter_to_nearest_booth, get_distance_to_booth
from booth import BoothManager
from graph import Graph
from voter import VoterManager


DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
VOTERS_FILE = os.path.join(DATA_DIR, "voters.json")
BOOTHS_FILE = os.path.join(DATA_DIR, "booths.json")
LOCATIONS_FILE = os.path.join(DATA_DIR, "locations.json")


def ensure_data_dir():
    """Create data directory if needed."""
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)


def load_data():
    """Load graph, voters, and booths from JSON files."""
    ensure_data_dir()
    graph = Graph()
    voter_manager = VoterManager()
    booth_manager = BoothManager()

    if os.path.exists(LOCATIONS_FILE):
        try:
            with open(LOCATIONS_FILE, "r", encoding="utf-8") as file:
                graph = Graph.from_dict(json.load(file))
        except (json.JSONDecodeError, OSError, ValueError):
            pass

    if os.path.exists(BOOTHS_FILE):
        try:
            with open(BOOTHS_FILE, "r", encoding="utf-8") as file:
                data = json.load(file)
                if isinstance(data, list):
                    booth_manager.load_from_list(data)
        except (json.JSONDecodeError, OSError, ValueError):
            pass

    if os.path.exists(VOTERS_FILE):
        try:
            with open(VOTERS_FILE, "r", encoding="utf-8") as file:
                data = json.load(file)
                if isinstance(data, list):
                    voter_manager.load_from_list(data)
        except (json.JSONDecodeError, OSError, ValueError):
            pass

    return graph, voter_manager, booth_manager


def save_data(graph, voter_manager, booth_manager):
    """Save graph, voters, and booths to JSON files."""
    ensure_data_dir()
    with open(LOCATIONS_FILE, "w", encoding="utf-8") as file:
        json.dump(graph.to_dict(), file, indent=4)
    with open(BOOTHS_FILE, "w", encoding="utf-8") as file:
        json.dump(booth_manager.to_list(), file, indent=4)
    with open(VOTERS_FILE, "w", encoding="utf-8") as file:
        json.dump(voter_manager.to_list(), file, indent=4)


def init_state():
    """Initialize session state once."""
    if "initialized" not in st.session_state:
        graph, voter_manager, booth_manager = load_data()
        st.session_state.graph = graph
        st.session_state.voter_manager = voter_manager
        st.session_state.booth_manager = booth_manager
        st.session_state.initialized = True
        st.session_state.last_allocation = None


def persist():
    """Persist current session state to JSON."""
    save_data(st.session_state.graph, st.session_state.voter_manager, st.session_state.booth_manager)


def voters_df(voter_manager):
    rows = []
    for voter_id in sorted(voter_manager.voters.keys()):
        v = voter_manager.voters[voter_id]
        rows.append({
            "Voter ID": v["voter_id"],
            "Name": v["name"],
            "Location": v["location"],
            "Assigned Booth": v["assigned_booth_id"] or "Not Assigned",
            "Status": v["status"],
        })
    return pd.DataFrame(rows)


def booths_df(booth_manager):
    rows = []
    for booth_id in sorted(booth_manager.booths.keys()):
        b = booth_manager.booths[booth_id]
        rows.append({
            "Booth ID": b["booth_id"],
            "Name": b["name"],
            "Location": b["location"],
            "Max Capacity": b["max_capacity"],
            "Allocated": b["allocated_count"],
            "Remaining": b["remaining_capacity"],
        })
    return pd.DataFrame(rows)


def graph_edges_df(graph):
    rows = []
    seen = set()
    for src in sorted(graph.adjacency_list.keys()):
        for dst, dist in sorted(graph.adjacency_list[src].items()):
            key = tuple(sorted([src, dst]))
            if key in seen:
                continue
            seen.add(key)
            rows.append({"From": key[0], "To": key[1], "Distance (km)": dist})
    return pd.DataFrame(rows)


def graph_to_dot(graph):
    """Create a Graphviz DOT string for visualization."""
    lines = ["graph G {", "  rankdir=LR;", "  node [shape=circle, style=filled, fillcolor=lightblue];"]
    seen = set()
    for src in sorted(graph.adjacency_list.keys()):
        # Ensure isolated nodes appear.
        lines.append(f'  "{src}";')
        for dst, dist in sorted(graph.adjacency_list[src].items()):
            key = tuple(sorted([src, dst]))
            if key in seen:
                continue
            seen.add(key)
            lines.append(f'  "{key[0]}" -- "{key[1]}" [label="{dist} km"];')
    lines.append("}")
    return "\n".join(lines)


# -------------------- UI --------------------

st.set_page_config(page_title="Polling Booth Allocator", page_icon="🗳️", layout="wide")
init_state()

graph = st.session_state.graph
voter_manager = st.session_state.voter_manager
booth_manager = st.session_state.booth_manager

st.title("🗳️ Polling Booth Allocator")
st.caption("Python + DSA (Manual Dijkstra's Shortest Path) | Streamlit Frontend")

with st.sidebar:
    st.header("Menu")
    page = st.radio(
        "Select an action",
        [
            "1. Register a new voter",
            "2. Add a polling booth",
            "3. Add geographical locations",
            "4. Add connections between locations",
            "5. Display all registered voters",
            "6. Display all polling booths",
            "7. Display remaining capacity of every booth",
            "8. Allocate voter to nearest available booth",
            "9. Display shortest distance to selected booth",
            "10. Update booth capacity after allocation",
            "11. Search for a voter using voter ID",
            "12. Display all voter allocation details",
            "13. Display the geographical graph",
            "14. Display total voters assigned to each booth",
            "15. Exit / Save info",
        ],
    )
    st.divider()
    st.write("**Quick stats**")
    st.write(f"Locations: {len(graph.get_locations())}")
    st.write(f"Voters: {len(voter_manager.voters)}")
    st.write(f"Booths: {len(booth_manager.booths)}")


if page.startswith("1."):
    st.subheader("Register a new voter")
    with st.form("register_voter_form"):
        voter_id = st.text_input("Voter ID")
        name = st.text_input("Voter Name")
        location = st.selectbox("Voter Location", options=[""] + graph.get_locations())
        submitted = st.form_submit_button("Register Voter")
    if submitted:
        if not location:
            st.error("Please select a location (add locations first if none exist).")
        else:
            ok, msg = voter_manager.register_voter(voter_id, name, location, graph)
            if ok:
                persist()
                st.success(msg)
            else:
                st.error(msg)

elif page.startswith("2."):
    st.subheader("Add a polling booth")
    with st.form("add_booth_form"):
        booth_id = st.text_input("Booth ID")
        name = st.text_input("Booth Name")
        location = st.selectbox("Booth Location", options=[""] + graph.get_locations())
        max_capacity = st.number_input("Maximum Capacity", min_value=1, step=1, value=1)
        submitted = st.form_submit_button("Add Booth")
    if submitted:
        if not location:
            st.error("Please select a location (add locations first if none exist).")
        else:
            ok, msg = booth_manager.add_booth(booth_id, name, location, int(max_capacity), graph)
            if ok:
                persist()
                st.success(msg)
            else:
                st.error(msg)

elif page.startswith("3."):
    st.subheader("Add geographical locations")
    with st.form("add_location_form"):
        location_name = st.text_input("Location Name")
        submitted = st.form_submit_button("Add Location")
    if submitted:
        ok, msg = graph.add_location(location_name)
        if ok:
            persist()
            st.success(msg)
        else:
            st.error(msg)

    st.markdown("### Existing locations")
    locs = graph.get_locations()
    if locs:
        st.write(", ".join(locs))
    else:
        st.info("No locations added yet.")

elif page.startswith("4."):
    st.subheader("Add connections between geographical locations")
    locations = graph.get_locations()
    if len(locations) < 2:
        st.info("Add at least 2 locations first.")
    with st.form("add_connection_form"):
        source = st.selectbox("Source Location", options=[""] + locations)
        destination = st.selectbox("Destination Location", options=[""] + locations)
        distance = st.number_input("Distance (km)", min_value=0.0, step=0.5, value=1.0, format="%.2f")
        submitted = st.form_submit_button("Add Connection")
    if submitted:
        if not source or not destination:
            st.error("Please select both source and destination.")
        else:
            ok, msg = graph.add_connection(source, destination, float(distance))
            if ok:
                persist()
                st.success(msg)
            else:
                st.error(msg)

elif page.startswith("5."):
    st.subheader("All registered voters")
    df = voters_df(voter_manager)
    if df.empty:
        st.info("No voters have been registered yet.")
    else:
        st.dataframe(df, use_container_width=True)

elif page.startswith("6."):
    st.subheader("All polling booths")
    df = booths_df(booth_manager)
    if df.empty:
        st.info("No polling booths have been added yet.")
    else:
        st.dataframe(df, use_container_width=True)

elif page.startswith("7."):
    st.subheader("Remaining capacity of every booth")
    df = booths_df(booth_manager)
    if df.empty:
        st.info("No polling booths have been added yet.")
    else:
        st.dataframe(df[["Booth ID", "Name", "Location", "Remaining"]], use_container_width=True)

elif page.startswith("8."):
    st.subheader("Allocate a voter to the nearest available polling booth")
    unallocated = [v["voter_id"] for v in voter_manager.voters.values() if v["status"] != "Allocated"]
    voter_id = st.selectbox("Select Voter ID (unallocated)", options=[""] + sorted(unallocated))
    if st.button("Allocate Nearest Booth", type="primary"):
        if not voter_id:
            st.error("Please select an unallocated voter.")
        else:
            ok, msg, details = allocate_voter_to_nearest_booth(voter_id, voter_manager, booth_manager, graph)
            if ok:
                persist()
                st.session_state.last_allocation = details
                st.success(msg)
            else:
                st.error(msg)

    if st.session_state.last_allocation:
        st.markdown("### Last allocation summary")
        st.json(st.session_state.last_allocation)

elif page.startswith("9."):
    st.subheader("Display shortest distance to the selected booth")
    voter_id = st.selectbox("Select Voter", options=[""] + sorted(voter_manager.voters.keys()))
    booth_id = st.selectbox("Select Booth", options=[""] + sorted(booth_manager.booths.keys()))
    if st.button("Calculate Shortest Distance"):
        if not voter_id or not booth_id:
            st.error("Please select both voter and booth.")
        else:
            voter = voter_manager.get_voter(voter_id)
            ok, msg, distance = get_distance_to_booth(graph, voter["location"], booth_manager, booth_id)
            if ok:
                st.success(msg)
                st.write(f"**Voter location:** {voter['location']}")
                st.write(f"**Distance:** {distance} km")
            else:
                st.error(msg)

elif page.startswith("10."):
    st.subheader("Update booth capacity after allocation")
    st.info("Capacity is reduced automatically during allocation (Option 8). Use this to change a booth's maximum capacity (admin correction).")
    booth_id = st.selectbox("Select Booth", options=[""] + sorted(booth_manager.booths.keys()))
    if booth_id:
        booth = booth_manager.get_booth(booth_id)
        st.write(f"Current max: {booth['max_capacity']} | Allocated: {booth['allocated_count']} | Remaining: {booth['remaining_capacity']}")
        new_cap = st.number_input("New maximum capacity", min_value=1, step=1, value=int(booth["max_capacity"]))
        if st.button("Update Capacity"):
            ok, msg = booth_manager.update_max_capacity(booth_id, int(new_cap))
            if ok:
                persist()
                st.success(msg)
            else:
                st.error(msg)

elif page.startswith("11."):
    st.subheader("Search for a voter using voter ID")
    voter_id = st.selectbox("Select Voter ID", options=[""] + sorted(voter_manager.voters.keys()))
    if st.button("Search"):
        if not voter_id:
            st.error("Please select a voter ID.")
        else:
            voter = voter_manager.get_voter(voter_id)
            if not voter:
                st.error("Voter not found.")
            else:
                st.table(pd.DataFrame([{
                    "Voter ID": voter["voter_id"],
                    "Name": voter["name"],
                    "Location": voter["location"],
                    "Assigned Booth": voter["assigned_booth_id"] or "Not Assigned",
                    "Status": voter["status"],
                }]))

elif page.startswith("12."):
    st.subheader("All voter allocation details")
    df = voters_df(voter_manager)
    if df.empty:
        st.info("No voters have been registered yet.")
    else:
        st.dataframe(df, use_container_width=True)

elif page.startswith("13."):
    st.subheader("Geographical graph")
    locs = graph.get_locations()
    if not locs:
        st.info("No locations have been added to the graph yet.")
    else:
        st.markdown("### Adjacency list")
        for location in locs:
            neighbors = graph.adjacency_list[location]
            if not neighbors:
                st.write(f"- **{location}** → No connections")
            else:
                conn = ", ".join([f"{n} ({d} km)" for n, d in sorted(neighbors.items())])
                st.write(f"- **{location}** → {conn}")

        st.markdown("### Connections table")
        edges = graph_edges_df(graph)
        if edges.empty:
            st.info("No connections added yet.")
        else:
            st.dataframe(edges, use_container_width=True)

        st.markdown("### Graph visualization")
        try:
            st.graphviz_chart(graph_to_dot(graph), use_container_width=True)
        except Exception:
            st.warning("Graphviz visualization is unavailable in this environment. The adjacency list above shows the graph.")

elif page.startswith("14."):
    st.subheader("Total voters assigned to each booth")
    df = booths_df(booth_manager)
    if df.empty:
        st.info("No polling booths have been added yet.")
    else:
        st.dataframe(df[["Booth ID", "Name", "Location", "Allocated"]].rename(columns={"Allocated": "Total Assigned"}), use_container_width=True)

elif page.startswith("15."):
    st.subheader("Exit / Save")
    st.success("Data is saved automatically after changes. You can close this browser tab safely.")
    if st.button("Save now"):
        persist()
        st.success("Data saved to data/ JSON files.")
    st.write("To stop the server, press `Ctrl + C` in the terminal where Streamlit is running.")
