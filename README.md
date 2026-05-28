
# 🏭 Industrial Ink Marker Production Line

> A full-stack industrial automation simulation built with Python, Flask, Matplotlib, InfluxDB, and Grafana.

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square&logo=python)
![Flask](https://img.shields.io/badge/Flask-3.x-black?style=flat-square&logo=flask)
![InfluxDB](https://img.shields.io/badge/InfluxDB-2.7-purple?style=flat-square&logo=influxdb)
![Grafana](https://img.shields.io/badge/Grafana-11.0-orange?style=flat-square&logo=grafana)
![Docker](https://img.shields.io/badge/Docker-Compose-blue?style=flat-square&logo=docker)

---

## 📖 What Is This Project?

This project simulates a **real industrial ink marker factory** from end to end. Every stage of the production line — component manufacturing, quality inspection, assembly, and packaging — is modelled in Python using object-oriented programming.

On top of the simulation engine, there are three interfaces:

- A **real-time animated HMI** (Matplotlib) showing the conveyor belt, moving parts, and reject bin
- A **web dashboard** (Flask) for operator control — start, stop, reset, and live stats
- A **live telemetry stack** (InfluxDB + Grafana) for monitoring temperature, production counts, and machine state over time

---

## 🗂️ Project Structure

```
ink-marker-production-line/
│
├── app.py                    ← Flask web server + background simulation thread
├── marker_production_line.py ← Core OOP production engine (all factory logic)
├── animation.py              ← Matplotlib real-time animated HMI
├── requirements.txt          ← Python dependencies
├── docker-compose.yml        ← InfluxDB + Grafana containers
│
├── templates/
│   └── index.html            ← Web dashboard frontend
│
└── static/
    ├── style.css             ← Dashboard styling
    └── app.js                ← Frontend JS (polls /api/state every second)
```

---

## ⚙️ How It Works

### Production Engine — `marker_production_line.py`

The factory is modelled as a chain of Python classes:

| Class | Role |
|---|---|
| `ComponentMaker` | Manufactures one part type (Barrel, Ink, Tip, Cap, Label) with a configurable defect rate |
| `QualityControl` | Inspects parts with a 95% detection rate; defects that slip through are counted as escapes |
| `AssemblyStation` | Assembles five components into a finished marker; has its own 4% assembly defect rate |
| `ProductionLine` | Orchestrates everything; tracks totals, manages component bins, and fires alarms |

**Alarm logic:** if the reject rate over the last 20 production cycles exceeds 30%, the line enters `FAULTED` state and temperature spikes.

### Flask Web App — `app.py`

- A background daemon thread calls `ProductionLine.run_cycle()` every second
- Results are stored in `factory_state` — a shared dict
- The frontend calls `/api/state` every second to update the dashboard live
- Environment variables control all InfluxDB connection settings (no hardcoded secrets needed)

### Animation HMI — `animation.py`

- Runs independently of Flask (no server needed)
- `FuncAnimation` redraws the scene every 120 ms
- Good parts travel along the belt; bad parts animate downward into the reject bin
- Station LEDs and title bar turn red during an active alarm

---

## 🚀 Getting Started

### Prerequisites

Make sure you have these installed before starting:

- **Python 3.10+** — [Download here](https://www.python.org/downloads/)
- **Docker Desktop** — [Download here](https://www.docker.com/products/docker-desktop/) (needed for InfluxDB and Grafana)
- **Git** — [Download here](https://git-scm.com/)

---

### Step 1 — Clone the Repository

Open a terminal and run:

```bash
git clone https://github.com/alinawazbaloch720-prog/ink-marker-production-line.git
cd ink-marker-production-line

---

### Step 2 — Install Python Dependencies

```bash
pip install -r requirements.txt
```

This installs: `flask`, `matplotlib`, `influxdb-client`, `plotly`, `pandas`, `numpy`, `gunicorn`.

---

### Step 3 — Start InfluxDB and Grafana

Make sure Docker Desktop is running, then:

```bash
docker-compose up -d
```

This starts two containers:

| Service | URL | Credentials |
|---|---|---|
| InfluxDB | http://localhost:8086 | admin / admin12345 |
| Grafana | http://localhost:3000 | admin / admin |

> The first time this runs, InfluxDB auto-creates the `lecture` organisation, `factory` bucket, and admin token. This takes about 10–15 seconds.

---

### Step 4 — Run the Flask Web Dashboard

```bash
python app.py
```

Then open your browser and go to:

```
http://localhost:5000
```

You will see the live HMI dashboard. Click **START** to begin the simulation.

---

### Step 5 — (Optional) Run the Animated HMI

In a separate terminal:

```bash
python animation.py
```

This opens a Matplotlib window showing the animated factory floor. It runs completely independently — no Flask server needed.

---

### Step 6 — Connect Grafana to InfluxDB

1. Open **http://localhost:3000** and log in with `admin` / `admin`
2. Go to **Connections → Data Sources → Add data source**
3. Choose **InfluxDB** and fill in:

| Field | Value |
|---|---|
| Query Language | Flux |
| URL | `http://influxdb:8086` |
| Organisation | `lecture` |
| Token | `my-super-secret-token` |
| Default Bucket | `factory` |

4. Click **Save & Test** — it should say "datasource is working"
5. Create panels using the `factory` bucket, measurement `machine`, fields: `temperature`, `good_parts`, `rejected_parts`, `state`

---

## 🌐 Environment Variables

You can override defaults by setting these before running `app.py`:

| Variable | Default | Description |
|---|---|---|
| `INFLUX_URL` | `http://localhost:8086` | InfluxDB server URL |
| `INFLUX_TOKEN` | `my-super-secret-token` | InfluxDB auth token |
| `INFLUX_ORG` | `lecture` | InfluxDB organisation name |
| `INFLUX_BUCKET` | `factory` | InfluxDB bucket name |
| `FLASK_DEBUG` | `0` | Set to `1` for debug mode |

**Example (Linux/Mac):**
```bash
export INFLUX_URL=http://localhost:8086
python app.py
```

**Example (Windows CMD):**
```cmd
set INFLUX_URL=http://localhost:8086
python app.py
```

---

## 🛑 Stopping Everything

Stop the Flask server: press `Ctrl + C` in its terminal.

Stop Docker containers:
```bash
docker-compose down
```

To also delete all stored data (InfluxDB + Grafana volumes):
```bash
docker-compose down -v
```

---

## 🔌 API Reference

The Flask app exposes these endpoints:

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Serves the web dashboard |
| `GET` | `/api/state` | Returns live factory state as JSON |
| `POST` | `/start` | Starts the production simulation |
| `POST` | `/stop` | Pauses the simulation |
| `POST` | `/reset` | Resets all counters and creates a fresh production line |

**Example `/api/state` response:**
```json
{
  "running": true,
  "good": 142,
  "reject": 18,
  "alarm": false,
  "temperature": 59.4,
  "state": "RUNNING",
  "defect_reason": "No active defect"
}
```

---

## 🏭 Industrial Concepts Demonstrated

| Concept | How It's Implemented |
|---|---|
| **MES** — Manufacturing Execution Systems | Production counters, state tracking, defect reasons |
| **HMI** — Human Machine Interface | Matplotlib animation + Flask web dashboard |
| **SCADA** principles | Real-time data acquisition, alarm management, operator control |
| **Quality Control** | Defect injection per station, 95% detection rate, escaped-defect tracking |
| **OEE Monitoring** | Good vs. rejected parts counters with rolling alarm threshold |
| **Industrial Telemetry** | Time-series data written to InfluxDB every cycle |

---

## 🐛 Troubleshooting

**Flask app crashes on start:**
Make sure all dependencies are installed: `pip install -r requirements.txt`

**InfluxDB write errors in the terminal:**
Docker containers may still be starting. Wait 15 seconds after `docker-compose up -d` and restart the Flask app.

**Grafana shows no data:**
Check the data source is configured correctly (especially the URL should be `http://influxdb:8086` not `http://localhost:8086` — Grafana runs inside Docker and uses the service name).

**Animation window doesn't open:**
On some systems Matplotlib needs a display backend. Try: `pip install pyqt5` or run with `MPLBACKEND=TkAgg python animation.py`

---

## 📦 Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.10+ | Core simulation engine |
| Flask | Web server and REST API |
| Matplotlib | Real-time animated factory HMI |
| InfluxDB 2.7 | Time-series telemetry database |
| Grafana 11.0 | Industrial monitoring dashboards |
| Docker Compose | Container orchestration |
| HTML / CSS / JS | Web dashboard frontend |

---

## 📄 License

This project was created for educational purposes as part of an industrial automation course.
# ink-marker-production-line
>>>>>>> 031b4167757c1ef10a87fe51a787e8c3124c7bd7
