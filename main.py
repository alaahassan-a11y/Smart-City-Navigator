import pandas as pd
import streamlit as st

from algorithms import run_all_algorithms
from city_data import LOCATIONS, ROADS, build_graph, toggle_road_status
from game import PoliceVsThiefGame
from visualization import create_map

st.set_page_config(
    page_title="Smart City Navigator",
    page_icon="🗺️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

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

st.html("""
<div style="
    background: linear-gradient(120deg, #172554, #1E40AF, #0369A1);
    padding: 28px;
    border-radius: 18px;
    margin-bottom: 25px;
    border: 1px solid #2563EB;
">
    <h1 style="color: white; margin: 0; font-size: 32px;">
        🗺️ SMART CITY NAVIGATOR
    </h1>
    <p style="color: #BAE6FD; margin-top: 10px; font-size: 15px;">
        Intelligent Route Planning & AI-Based City Simulation
    </p>
    <p style="color: #E0F2FE; margin-bottom: 0; font-size: 13px;">
        📍 Alexandria, Egypt
    </p>
</div>
""")

st.sidebar.title("🧭 SMART NAV")
st.sidebar.caption("Control Center")
st.sidebar.markdown("---")

mode = st.sidebar.radio(
    "📌 Choose Application Mode",
    ["Route Finder", "Police vs Thief"],
)

if mode == "Route Finder":
    st.header("📍 Route Finder")

    locations = list(LOCATIONS.keys())
    col1, col2, col3 = st.columns([2, 2, 2])

    with col1:
        start = st.selectbox("Starting Location", locations)

    with col2:
        goal = st.selectbox("Destination", locations, index=1)

    with col3:
        selected_algo_view = st.selectbox(
            "Algorithm View / Highlight",
            ["All (Compare 4)", "BFS", "UCS", "A*", "Bidirectional"],
        )

    st.divider()
    st.subheader("🚧 Road Management")

    selected_road_index = st.selectbox(
        "Choose a road",
        range(len(ROADS)),
        format_func=lambda i: (
            f"{ROADS[i]['u']} ↔ {ROADS[i]['v']} "
            f"({ROADS[i]['cost']} km) - "
            f"{'Open' if ROADS[i]['status'] == 'open' else 'Closed'}"
        ),
    )

    selected_road = ROADS[selected_road_index]

    if selected_road["status"] == "open":
        if st.button("🔴 Close Selected Road"):
            toggle_road_status(selected_road["u"], selected_road["v"])
            st.rerun()
    else:
        if st.button("🟢 Open Selected Road"):
            toggle_road_status(selected_road["u"], selected_road["v"])
            st.rerun()

    st.divider()

    if st.button("🔍 Find Routes", type="primary"):
        if start == goal:
            st.warning("Choose two different locations.")
        else:
            graph = build_graph(include_closed=True)
            results = run_all_algorithms(graph, start, goal)

            if selected_algo_view != "All (Compare 4)":
                filtered_results = [r for r in results if r["algorithm"] == selected_algo_view]
            else:
                filtered_results = results

            st.subheader("📊 Algorithm Results Table")

            table_rows = []
            routes_by_algo = {}

            for res in results:
                routes_by_algo[res["algorithm"]] = res["path"]

            for res in filtered_results:
                table_rows.append(
                    {
                        "Algorithm": res["algorithm"],
                        "Path Cost (km)": "No Path" if res["path"] is None else res["cost"],
                        "Expanded Nodes": res["expanded"],
                        "Run Time (ms)": res["time_ms"],
                        "Optimality": res.get("optimal", "N/A"),
                        "Route": "No Path" if not res["path"] else " → ".join(res["path"]),
                    }
                )

            df_results = pd.DataFrame(table_rows)
            st.dataframe(df_results, use_container_width=True, hide_index=True)

            st.subheader("🗺️ Alexandria Network Map")
            fig = create_map(
                routes_by_algo=routes_by_algo,
                highlighted_algo=selected_algo_view,
                start=start,
                goal=goal,
            )
            st.pyplot(fig)

elif mode == "Police vs Thief":
    st.header("🚔 Police vs Thief")
    st.write("Human vs AI using Minimax and Alpha-Beta Pruning.")
    st.info("You control the Thief 🏃. The Computer controls the Police 🚔.")

    if "chase_game" not in st.session_state:
        st.session_state.chase_game = PoliceVsThiefGame()

    game = st.session_state.chase_game

    depth = st.slider(
        "AI Search Depth",
        min_value=1,
        max_value=6,
        value=3,
    )

    st.divider()

    col1, col2 = st.columns(2)
    with col1:
        st.metric("🏃 Your Position (Thief)", game.thief_pos)
    with col2:
        st.metric("🚔 AI Position (Police)", game.police_pos)

    st.write("Turn:", "Your Turn" if game.is_thief_turn else "AI Turn")
    st.divider()

    status = game.is_game_over()

    if status == "POLICE_WIN":
        st.error("🚔 Police Wins! The AI caught the thief.")
    elif status == "THIEF_WIN":
        st.success("🏃 You Win! The thief reached an exit.")
    else:
        if game.is_thief_turn:
            st.subheader("🎮 Your Turn - Move the Thief")
            graph = build_graph(include_closed=True)
            legal_moves = game.get_legal_adjacent_moves(graph, for_thief=True)

            next_move = st.selectbox("Choose your next location", legal_moves)

            if st.button("Move Thief", type="primary"):
                success = game.apply_single_turn_move(next_move, graph)
                if success:
                    if game.is_game_over() is None:
                        ai_info = game.step_minimax_turn(depth=depth)
                        st.session_state.last_game_info = ai_info
                    st.rerun()
                else:
                    st.error("Invalid move!")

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

    st.subheader("🗺️ Game Map")
    fig = create_map(
        path=None,
        police=game.police_pos,
        thief=game.thief_pos,
        exits=game.exits,
    )
    st.pyplot(fig)

    st.subheader("📜 Game History")
    if game.history:
        for move in game.history:
            st.write(move)
    else:
        st.info("No moves yet.")

    st.divider()

    if st.button("🔄 Restart Game"):
        st.session_state.chase_game = PoliceVsThiefGame()
        if "last_game_info" in st.session_state:
            del st.session_state.last_game_info
        st.rerun()        
