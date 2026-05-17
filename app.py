from flask import Flask, render_template, jsonify, request
                temperature = random.uniform(55, 64)
            else:
                temperature = random.uniform(40, 50)

            factory_state["temperature"] = round(temperature, 2)

            point = (
                Point("machine")
                .tag("line", "A")
                .field("temperature", temperature)
                .field("good_parts", factory_state["good"])
                .field("rejected_parts", factory_state["reject"])
                .field("state", machine_state)
                .time(datetime.now(timezone.utc))
            )

            write_api.write(bucket=BUCKET, record=point)

        time.sleep(1)


thread = threading.Thread(target=simulation_loop)
thread.daemon = True
thread.start()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/state")
def get_state():
    return jsonify(factory_state)


@app.route("/start", methods=["POST"])
def start():
    factory_state["running"] = True
    return jsonify({"status": "started"})


@app.route("/stop", methods=["POST"])
def stop():
    factory_state["running"] = False
    return jsonify({"status": "stopped"})


@app.route("/reset", methods=["POST"])
def reset():

    global line

    line = ProductionLine()

    factory_state["good"] = 0
    factory_state["reject"] = 0
    factory_state["alarm"] = False

    return jsonify({"status": "reset"})


if __name__ == "__main__":
    app.run(debug=True)