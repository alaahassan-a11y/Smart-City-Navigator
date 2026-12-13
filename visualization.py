"""Matplotlib map of roads, routes, police, thief and exits."""
import matplotlib.pyplot as plt

from city_data import LOCATIONS, ROADS

ALGORITHM_COLORS = {
    "BFS": "#F43F5E",            
    "UCS": "#38BDF8",             
    "A*": "#A855F7",             
    "Bidirectional": "#FBBF24",   
}

ALGORITHM_OFFSETS = {
    "BFS": (-2.2, -2.2),
    "UCS": (-0.7, -0.7),
    "A*": (0.7, 0.7),
    "Bidirectional": (2.2, 2.2),
}


def create_map(
    path=None,
    routes_by_algo=None,
    highlighted_algo=None,
    start=None,
    goal=None,
    police=None,
    thief=None,
    exits=None,
):
    fig, ax = plt.subplots(figsize=(14, 8))

    fig.patch.set_facecolor("#0F172A")
    ax.set_facecolor("#111C30")

    if exits is None:
        exits = ["المنتزه", "أبيس", "قلعة قايتباي"]

    
    for road in ROADS:
        u = road["u"]
        v = road["v"]

        x1, y1 = LOCATIONS[u]
        x2, y2 = LOCATIONS[v]

        if road["status"] == "open":
            ax.plot(
                [x1, x2],
                [y1, y2],
                color="#64748B",
                linewidth=2,
                linestyle="-",
                alpha=0.65,
                zorder=1,
            )
        else:
            ax.plot(
                [x1, x2],
                [y1, y2],
                color="#EF4444",
                linewidth=2,
                linestyle="--",
                alpha=0.9,
                zorder=2,
            )

    legend_items = []
    plotted_nodes = set()

    
    if routes_by_algo:
        for algo_name, algo_path in routes_by_algo.items():
            if not algo_path or len(algo_path) < 2:
                continue

            is_focused = highlighted_algo in (None, "All (Compare 4)") or highlighted_algo == algo_name
            color = ALGORITHM_COLORS.get(algo_name, "#38BDF8")
            dx, dy = ALGORITHM_OFFSETS.get(algo_name, (0.0, 0.0))
            linewidth = 4.5 if (highlighted_algo == algo_name) else (3.2 if is_focused else 2.0)
            alpha = 0.95 if is_focused else 0.25

            for i in range(len(algo_path) - 1):
                u = algo_path[i]
                v = algo_path[i + 1]
                x1, y1 = LOCATIONS[u]
                x2, y2 = LOCATIONS[v]

                ax.plot(
                    [x1 + dx, x2 + dx],
                    [y1 + dy, y2 + dy],
                    color=color,
                    linewidth=linewidth,
                    linestyle="-",
                    alpha=alpha,
                    zorder=4 if highlighted_algo == algo_name else 3,
                )

            for node in algo_path:
                plotted_nodes.add(node)

            legend_items.append(
                plt.Line2D(
                    [0],
                    [0],
                    color=color,
                    linewidth=3.5,
                    label=f"{algo_name} Route",
                )
            )

    
    elif path and len(path) > 1:
        for i in range(len(path) - 1):
            u = path[i]
            v = path[i + 1]
            x1, y1 = LOCATIONS[u]
            x2, y2 = LOCATIONS[v]
            ax.plot(
                [x1, x2],
                [y1, y2],
                color="#38BDF8",
                linewidth=5,
                linestyle="-",
                zorder=3,
            )
            plotted_nodes.update([u, v])

   
    if police is not None or thief is not None:
        for exit_name in exits:
            if exit_name in LOCATIONS:
                x, y = LOCATIONS[exit_name]
                ax.scatter(
                    x,
                    y,
                    color="#22C55E",
                    s=230,
                    marker="*",
                    edgecolors="white",
                    linewidths=1.2,
                    zorder=5,
                )

    
    for name, (x, y) in LOCATIONS.items():
        if name in [police, thief]:
            continue

        if name == start:
            color = "#22C55E"
            size = 150
        elif name == goal:
            color = "#F59E0B"
            size = 150
        elif (police is not None or thief is not None) and name in exits:
            color = "#22C55E"
            size = 80
        elif name in plotted_nodes:
            color = "#38BDF8"
            size = 105
        else:
            color = "#CBD5E1"
            size = 65

        ax.scatter(
            x,
            y,
            color=color,
            s=size,
            edgecolors="white",
            linewidths=0.7,
            zorder=5,
        )

        ax.annotate(
            name,
            (x, y),
            xytext=(6, 8),
            textcoords="offset points",
            fontsize=8,
            fontweight="bold",
            color="#F8FAFC",
            zorder=6,
        )

    
    if police in LOCATIONS:
        px, py = LOCATIONS[police]
        ax.scatter(
            px,
            py,
            color="#2563EB",
            s=350,
            marker="s",
            edgecolors="white",
            linewidths=2,
            zorder=8,
            label="Police",
        )
        ax.annotate(
            "POLICE",
            (px, py),
            xytext=(0, 17),
            textcoords="offset points",
            ha="center",
            color="#60A5FA",
            fontsize=10,
            fontweight="bold",
            zorder=9,
        )

    if thief in LOCATIONS:
        tx, ty = LOCATIONS[thief]
        ax.scatter(
            tx,
            ty,
            color="#EF4444",
            s=350,
            marker="o",
            edgecolors="white",
            linewidths=2,
            zorder=8,
            label="Thief",
        )
        ax.annotate(
            "THIEF",
            (tx, ty),
            xytext=(0, 17),
            textcoords="offset points",
            ha="center",
            color="#F87171",
            fontsize=10,
            fontweight="bold",
            zorder=9,
        )

    title = "POLICE VS THIEF - ALEXANDRIA" if (police is not None or thief is not None) else "SMART CITY NAVIGATOR - ALEXANDRIA"
    ax.set_title(
        title,
        fontsize=17,
        fontweight="bold",
        color="#38BDF8",
        pad=20,
    )

    if police is not None:
        legend_items.append(
            plt.Line2D(
                [0], [0],
                marker="s",
                color="w",
                markerfacecolor="#2563EB",
                markersize=11,
                label="Police",
            )
        )

    if thief is not None:
        legend_items.append(
            plt.Line2D(
                [0], [0],
                marker="o",
                color="w",
                markerfacecolor="#EF4444",
                markersize=11,
                label="Thief",
            )
        )

    if (police is not None or thief is not None) and exits:
        legend_items.append(
            plt.Line2D(
                [0], [0],
                marker="*",
                color="w",
                markerfacecolor="#22C55E",
                markersize=13,
                label="Escape Exit",
            )
        )

    if legend_items:
        ax.legend(
            handles=legend_items,
            loc="lower right",
            facecolor="#1E293B",
            edgecolor="#334155",
            labelcolor="white",
        )

    ax.invert_yaxis()
    ax.axis("off")
    ax.margins(0.12)

    fig.tight_layout()
    return fig
