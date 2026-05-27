import random
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.animation import FuncAnimation
from marker_production_line import ProductionLine

line = ProductionLine()

fig, ax = plt.subplots(figsize=(13, 6))
fig.patch.set_facecolor("#1a1a2e")
ax.set_facecolor("#16213e")

good    = 0
rejects = 0
items   = []

STATIONS = [
    {"x": 1.0,  "label": "BARREL"},
    {"x": 3.0,  "label": "INK"},
    {"x": 5.0,  "label": "TIP"},
    {"x": 7.5,  "label": "ASSEMBLY"},
    {"x": 10.0, "label": "PACKAGING"},
]

REJECT_BIN_X = 11.95


def update(frame):
    global good, rejects, items

    state   = line.run_cycle()
    good    = state["good"]
    rejects = state["reject"]
    alarm   = state["alarm"]

    if random.random() < 0.75:
        quality = "BAD" if random.random() < 0.12 else "GOOD"
        items.append({"x": 0.0, "quality": quality, "dropping": False, "drop_y": 2.5})

    for item in items:
       
        if item["quality"] == "BAD" and item["x"] >= 9.0:
            item["dropping"] = True

        if item["dropping"]:
            item["x"]      += 0.06             
            item["drop_y"] -= 0.18               
        else:
            item["x"] += 0.18

   
    items = [
        it for it in items
        if it["x"] <= 12.5 and it["drop_y"] > 0.3   
    ]

    ax.clear()
    ax.set_facecolor("#16213e")
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 6)
    ax.axis("off")

    title = f"  INK MARKER FACTORY   |   GOOD: {good}   |   REJECTED: {rejects}  "
    if alarm:
        ax.set_title(title + "  ⚠ ALARM ACTIVE", color="red",
                     fontsize=13, fontweight="bold", pad=10,
                     backgroundcolor="#3d0000")
    else:
        ax.set_title(title, color="#00ff88",
                     fontsize=13, fontweight="bold", pad=10)

    ax.plot([0, 13], [2.5, 2.5], color="#555577", linewidth=8, zorder=1)
    ax.plot([0, 13], [2.5, 2.5], color="#333355", linewidth=6, zorder=1,
            linestyle="--", dashes=(8, 6))

    reject_patch = mpatches.FancyBboxPatch(
        (11.2, 0.3), 1.5, 1.2,
        boxstyle="round,pad=0.1",
        linewidth=1, edgecolor="#ff4444", facecolor="#3d0000"
    )
    ax.add_patch(reject_patch)
    ax.text(11.95, 0.95, "REJECT\nBIN", color="#ff4444",
            fontsize=7, ha="center", va="center", fontweight="bold")

    for st in STATIONS:
        sx     = st["x"]
        colour = "#cc3300" if alarm else "#006633"
        box    = mpatches.FancyBboxPatch(
            (sx - 0.45, 3.0), 1.1, 1.0,
            boxstyle="round,pad=0.08",
            linewidth=1.5, edgecolor="#aaaacc", facecolor=colour
        )
        ax.add_patch(box)
        ax.text(sx + 0.1, 3.5, st["label"],
                color="white", fontsize=7.5, fontweight="bold",
                ha="center", va="center")
        led_colour = "#ff2200" if alarm else "#00ff66"
        ax.scatter([sx + 0.1], [4.25], s=60, c=led_colour, zorder=5)

   
    for item in items:
        ix = item["x"]
        if item["dropping"]:
            ax.scatter([ix], [item["drop_y"]], s=220, c="#ff2200",
                       edgecolors="white", linewidths=0.5, zorder=4)   # ← CHANGED
        else:
            ax.scatter([ix], [2.5], s=220, c="#00cc44",
                       edgecolors="white", linewidths=0.5, zorder=4)

    kpi_text = (
        f"Temp: {state['temperature']} °C\n"
        f"Alarm: {'YES ⚠' if alarm else 'No'}"
    )
    ax.text(0.2, 0.4, kpi_text, color="#aaaaff",
            fontsize=8, va="bottom", family="monospace")


ani = FuncAnimation(fig, update, interval=120, cache_frame_data=False)
plt.tight_layout()
plt.show()
