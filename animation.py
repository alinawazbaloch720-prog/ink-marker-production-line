import matplotlib.pyplot as plt
    labels = [
        "BARREL",
        "INK",
        "TIP",
        "ASSEMBLY",
        "PACKAGING"
    ]

    for x, label in zip(stations, labels):

        ax.add_patch(
            plt.Rectangle((x, 2), 1, 1, fill=True)
        )

        ax.text(x + 0.1, 3.3, label)

    if random.random() < 0.8:

        quality = "GOOD"

        if random.random() < 0.15:
            quality = "BAD"

        items.append({
            "x": 0,
            "quality": quality
        })

    for item in items:

        item["x"] += 0.15

        color = "lime"

        if item["quality"] == "BAD":
            color = "red"

        ax.scatter(item["x"], 2.5, s=300, c=color)

        if item["quality"] == "BAD" and item["x"] > 5:

            ax.scatter(item["x"], 1, s=300, c="red")
            rejects += 1
            item["x"] = 100

        elif item["x"] > 11:

            good += 1
            item["x"] = 100


ani = FuncAnimation(fig, update, interval=100)

plt.show()