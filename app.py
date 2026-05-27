import os
import threading
import time
from datetime import datetime, timezone

from flask import Flask, jsonify, render_template, request
from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS

from marker_production_line import ProductionLine

app = Flask(__name__)


INFLUX_URL   = os.environ.get("INFLUX_URL",   "http://localhost:8086")
INFLUX_TOKEN = os.environ.get("INFLUX_TOKEN", "my-super-secret-token")
INFLUX_ORG   = os.environ.get("INFLUX_ORG",  "lecture")
BUCKET       = os.environ.get("INFLUX_BUCKET","factory")

client    = InfluxDBClient(url=INFLUX_URL, token=INFLUX_TOKEN, org=INFLUX_ORG)
write_api = client.write_api(write_options=SYNCHRONOUS)


factory_state = {
    "running":       False,
    "good":          0,
    "reject":        0,
    "alarm":         False,
    "temperature":   22.0,
    "state":         "IDLE",
    "defect_reason": "",          
}

line = ProductionLine()


def simulation_loop():
    global line

    while True:
        if factory_state["running"]:
            result = line.run_cycle()

            factory_state["good"]          = result["good"]
            factory_state["reject"]        = result["reject"]
            factory_state["alarm"]         = result["alarm"]
            factory_state["defect_reason"] = result["defect_reason"]

            factory_state["temperature"] = result["temperature"]   

            if factory_state["alarm"]:
                machine_state = "FAULTED"
            elif factory_state["running"]:
                machine_state = "RUNNING"
            else:
                machine_state = "IDLE"

            factory_state["state"] = machine_state

            try:
                point = (
                    Point("machine")
                    .tag("line", "A")
                    .field("temperature",    factory_state["temperature"])
                    .field("good_parts",     factory_state["good"])
                    .field("rejected_parts", factory_state["reject"])
                    .field("state",          machine_state)
                    .time(datetime.now(timezone.utc))
                )
                write_api.write(bucket=BUCKET, record=point)
            except Exception as exc:
                print(f"[InfluxDB write error] {exc}")
        else:
            factory_state["state"] = "IDLE"

        time.sleep(1)


thread = threading.Thread(target=simulation_loop, daemon=True)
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
    factory_state["good"]          = 0
    factory_state["reject"]        = 0
    factory_state["alarm"]         = False
    factory_state["temperature"]   = 22.0
    factory_state["state"]         = "IDLE"
    factory_state["defect_reason"] = ""     
    return jsonify({"status": "reset"})


if __name__ == "__main__":
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(debug=debug) 
