
import streamlit as st

from city_data import LOCATIONS, ROADS, build_graph, toggle_road_status
from algorithms import run_all_algorithms
from visualization import create_map
from game import PoliceVsThiefGame


# =====================================
# Page Configuration
# =====================================

st.set_page_config(
    page_title="Smart City Navigator",
    page_icon="🗺️",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# =====================================
# DARK MODERN DASHBOARD THEME
# =====================================

st.html("""
<style>

.stApp {
    background-color: #0F172A;
    color: #F8FAFC;
}

[data-testid="stHeader"] {
    background-color: transparent;
}

[data-testid="stSidebar"] {
    background-color: #111C30;
    border-right: 1px solid #26364F;
}

h1, h2, h3 {
    color: #F8FAFC !important;
    font-weight: 700 !important;
}

p, label {
    color: #CBD5E1;
}

.stButton > button {
    background: linear-gradient(90deg, #2563EB, #0EA5E9);
    color: white !important;
    border: none;
    border-radius: 10px;
    padding: 10px 20px;
    font-weight: 600;
    transition: 0.3s;
}

.stButton > button:hover {
    background: linear-gradient(90deg, #1D4ED8, #0284C7);
    transform: translateY(-2px);
}

[data-testid="stMetric"] {
    background-color: #1E293B;
    border: 1px solid #334155;
    padding: 18px;
    border-radius: 14px;
}

[data-testid="stMetricValue"] {
    color: #38BDF8;
}

[data-testid="stAlert"] {
    border-radius: 12px;
}

[data-baseweb="select"] > div {
    background-color: #1E293B;
    border-color: #334155;
    border-radius: 10px;
}

.stSelectbox label,
.stSlider label {
    color: #38BDF8 !important;
    font-weight: 600;
}

hr {
    border-color: #334155;
}

[data-testid="stPlotlyChart"],
[data-testid="stImage"] {
    border-radius: 14px;
}

</style>
""")


# =====================================
# PROFESSIONAL HEADER
# =====================================

st.html("""
<div style="
    background: linear-gradient(120deg, #172554, #1E40AF, #0369A1);
    padding: 28px;
    border-radius: 18px;
    margin-bottom: 25px;
    border: 1px solid #2563EB;
">
    <h1 style="
        color: white;
        margin: 0;
        font-size: 32px;
    ">
        🗺️ SMART CITY NAVIGATOR
    </h1>

    <p style="
        color: #BAE6FD;
        margin-top: 10px;
        font-size: 15px;
    ">
        Intelligent Route Planning & AI-Based City Simulation
    </p>

    <p style="
        color: #E0F2FE;
        margin-bottom: 0;
        font-size: 13px;
    ">
        📍 Alexandria, Egypt
    </p>
</div>
""")


# =====================================
# SIDEBAR
# =====================================

st.sidebar.title("🧭 SMART NAV")

st.sidebar.caption("Control Center")

st.sidebar.markdown("---")

mode = st.sidebar.radio(
    "📌 Choose Application Mode",
    ["Route Finder", "Police vs Thief"]
)


# =====================================
# ROUTE FINDER
# =====================================

if mode == "Route Finder":

    st.header("📍 Route Finder")

    locations = list(LOCATIONS.keys())

    col1, col2 = st.columns(2)

    with col1:
        start = st.selectbox("Starting Location", locations)

    with col2:
        goal = st.selectbox(
            "Destination",
            locations,
            index=1
        )

    st.divider()

    # Road Management
    st.subheader("🚧 Road Management")

    selected_road_index = st.selectbox(
        "Choose a road",
        range(len(ROADS)),
        format_func=lambda i: (
            f"{ROADS[i]['u']} ↔ {ROADS[i]['v']} "
            f"({ROADS[i]['cost']} km) - "
            f"{'Open' if ROADS[i]['status'] == 'open' else 'Closed'}"
        )
    )

    selected_road = ROADS[selected_road_index]

    if selected_road["status"] == "open":

        if st.button("🔴 Close Selected Road"):
            toggle_road_status(
                selected_road["u"],
                selected_road["v"]
            )
            st.rerun()

    else:

        if st.button("🟢 Open Selected Road"):
            toggle_road_status(
                selected_road["u"],
                selected_road["v"]
            )
            st.rerun()

    st.divider()

    # Find Routes
    if st.button("🔍 Find Routes", type="primary"):

        if start == goal:
            st.warning("Choose two different locations.")

        else:
            graph = build_graph(include_closed=True)

            results = run_all_algorithms(
                graph,
                start,
                goal
            )

            st.subheader("📊 Algorithm Results")

            for result in results:

                st.markdown(f"### {result['algorithm']}")

                if result["path"]:
                    st.success(
                        "Path: " + " → ".join(result["path"])
                    )
                    st.write(f"Cost: {result['cost']} km")
                else:
                    st.warning("No available path found.")

                st.write("Expanded Nodes:", result["expanded"])
                st.write("Execution Time:", result["time_ms"], "ms")
                st.write("Optimality:", result.get("optimal", "N/A"))

                st.divider()

            selected_path = next(
                (
                    result["path"]
                    for result in results
                    if result["path"]
                ),
                None
            )

            st.subheader("🗺️ Alexandria Network Map")

            fig = create_map(
                path=selected_path,
                start=start,
                goal=goal
            )

            st.pyplot(fig)


# =====================================
# POLICE VS THIEF
# =====================================

elif mode == "Police vs Thief":

    st.header("🚔 Police vs Thief")

    st.write("Human vs AI using Minimax and Alpha-Beta Pruning.")

    st.info(
        "You control the Thief 🏃. "
        "The Computer controls the Police 🚔."
    )

    # Initialize game
    if "chase_game" not in st.session_state:
        st.session_state.chase_game = PoliceVsThiefGame()

    game = st.session_state.chase_game

    # Search depth
    depth = st.slider(
        "AI Search Depth",
        min_value=1,
        max_value=6,
        value=3
    )

    st.divider()

    # Current positions
    col1, col2 = st.columns(2)

    with col1:
        st.metric("🏃 Your Position (Thief)", game.thief_pos)

    with col2:
        st.metric("🚔 AI Position (Police)", game.police_pos)

    st.write("Turn:", "Your Turn" if game.is_thief_turn else "AI Turn")

    st.divider()

    # Game status
    status = game.is_game_over()

    if status == "POLICE_WIN":

        st.error("🚔 Police Wins! The AI caught the thief.")

    elif status == "THIEF_WIN":

        st.success("🏃 You Win! The thief reached an exit.")

    else:

        # Human controls the thief
        if game.is_thief_turn:

            st.subheader("🎮 Your Turn - Move the Thief")

            graph = build_graph(include_closed=True)

            legal_moves = game.get_legal_adjacent_moves(
                graph,
                for_thief=True
            )

            next_move = st.selectbox(
                "Choose your next location",
                legal_moves
            )

            if st.button("Move Thief", type="primary"):

                success = game.apply_single_turn_move(
                    next_move,
                    graph
                )

                if success:

                    # AI Police responds automatically
                    if game.is_game_over() is None:

                        ai_info = game.step_minimax_turn(depth=depth)

                        st.session_state.last_game_info = ai_info

                    st.rerun()

                else:
                    st.error("Invalid move!")

    # AI analysis
    if "last_game_info" in st.session_state:

        info = st.session_state.last_game_info

        st.subheader("🧠 AI Analysis")

        st.write("AI Actor:", info["actor"])
        st.write("AI Chosen Move:", info["chosen_move"])
        st.write("Minimax Score:", info["score"])
        st.write("Evaluated States:", info["evaluated"])
        st.write("Pruned Branches:", info["pruned"])
        st.write("Distance Between Players:", info["road_gap_km"], "km")

    st.divider()

    # Game Map
    st.subheader("🗺️ Game Map")

    fig = create_map(
    path=None,
    police=game.police_pos,
    thief=game.thief_pos,
    exits=["المنتزه", "أبيس", "قلعة قايتباي"]
)
    

    st.pyplot(fig)

    # Game History
    st.subheader("📜 Game History")

    if game.history:

        for move in game.history:
            st.write(move)

    else:
        st.info("No moves yet.")

    st.divider()

    # Reset
    if st.button("🔄 Restart Game"):

        st.session_state.chase_game = PoliceVsThiefGame()

        if "last_game_info" in st.session_state:
            del st.session_state.last_game_info

        st.rerun()


