
import matplotlib.pyplot as plt

from city_data import LOCATIONS, ROADS


def create_map(
    path=None,
    start=None,
    goal=None,
    police=None,
    thief=None,
    exits=None
):
    """
    Draw Alexandria city network.

    Supports:
    - Normal route visualization.
    - Police vs Thief game visualization.
    """

    fig, ax = plt.subplots(figsize=(14, 8))

    # Dark map background
    fig.patch.set_facecolor("#0F172A")
    ax.set_facecolor("#111C30")

    # Default escape exits
    if exits is None:
        exits = ["المنتزه", "أبيس", "قلعة قايتباي"]

    # Draw all roads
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
                zorder=1
            )

        else:

            ax.plot(
                [x1, x2],
                [y1, y2],
                color="#EF4444",
                linewidth=2,
                linestyle="--",
                alpha=0.9,
                zorder=2
            )

    # Highlight selected route
    if path and len(path) > 1:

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
                zorder=3
            )

    # Draw escape exits
    for exit_name in exits:

        if exit_name in LOCATIONS:

            x, y = LOCATIONS[exit_name]

            ax.scatter(
                x, y,
                color="#22C55E",
                s=230,
                marker="*",
                edgecolors="white",
                linewidths=1.2,
                zorder=5
            )

    # Draw normal locations
    for name, (x, y) in LOCATIONS.items():

        if name in [police, thief]:
            continue

        if name in exits:
            color = "#22C55E"
            size = 75

        elif path and name in path:
            color = "#38BDF8"
            size = 110

        elif name == start:
            color = "#22C55E"
            size = 140

        elif name == goal:
            color = "#F59E0B"
            size = 140

        else:
            color = "#CBD5E1"
            size = 65

        ax.scatter(
            x, y,
            color=color,
            s=size,
            edgecolors="white",
            linewidths=0.7,
            zorder=4
        )

        ax.annotate(
            name,
            (x, y),
            xytext=(6, 8),
            textcoords="offset points",
            fontsize=8,
            fontweight="bold",
            color="#F8FAFC",
            zorder=6
        )

    # Draw Police
    if police in LOCATIONS:

        px, py = LOCATIONS[police]

        ax.scatter(
            px, py,
            color="#2563EB",
            s=350,
            marker="s",
            edgecolors="white",
            linewidths=2,
            zorder=8,
            label="Police"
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
            zorder=9
        )

    # Draw Thief
    if thief in LOCATIONS:

        tx, ty = LOCATIONS[thief]

        ax.scatter(
            tx, ty,
            color="#EF4444",
            s=350,
            marker="o",
            edgecolors="white",
            linewidths=2,
            zorder=8,
            label="Thief"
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
            zorder=9
        )

    # Map title
    if police is not None or thief is not None:

        title = "POLICE VS THIEF - ALEXANDRIA"

    else:

        title = "SMART CITY NAVIGATOR - ALEXANDRIA"

    ax.set_title(
        title,
        fontsize=17,
        fontweight="bold",
        color="#38BDF8",
        pad=20
    )

    # Legend
    legend_items = []

    if police is not None:
        legend_items.append(
            plt.Line2D(
                [0], [0],
                marker="s",
                color="w",
                markerfacecolor="#2563EB",
                markersize=11,
                label="Police"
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
                label="Thief"
            )
        )

    if exits:
        legend_items.append(
            plt.Line2D(
                [0], [0],
                marker="*",
                color="w",
                markerfacecolor="#22C55E",
                markersize=13,
                label="Escape Exit"
            )
        )

    if legend_items:

        ax.legend(
            handles=legend_items,
            loc="upper right",
            facecolor="#1E293B",
            edgecolor="#334155",
            labelcolor="white"
        )

    ax.invert_yaxis()
    ax.axis("off")
    ax.margins(0.12)

    fig.tight_layout()

    return fig

