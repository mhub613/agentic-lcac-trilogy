"""
Local Multi-Process Mesh Runner for LCAC Cyber-Physical Twin
Spawns the complete distributed environment on localhost:
- 1 Spatial RF Broker (Port 9050)
- 1 Root Base Station / Sink (Port 9000 with Observation Portal)
- 16 Distributed Sensor Nodes across 4 Sector Namespaces (Ports 8101-8116)
- 1 Autonomic Gemini AI Controller
"""
import subprocess
import sys
import os
import time
import signal

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

SECTORS = [
    {"name": "sector-nw", "x_range": (10.0, 45.0), "y_range": (10.0, 45.0), "count": 4},
    {"name": "sector-ne", "x_range": (55.0, 90.0), "y_range": (10.0, 45.0), "count": 4},
    {"name": "sector-sw", "x_range": (10.0, 45.0), "y_range": (55.0, 90.0), "count": 4},
    {"name": "sector-se", "x_range": (55.0, 90.0), "y_range": (55.0, 90.0), "count": 4},
]

processes = []

def cleanup(sig=None, frame=None):
    print("\n[Local Runner] Stopping all distributed processes...")
    for p in processes:
        try:
            p.terminate()
        except Exception:
            pass
    print("[Local Runner] All processes stopped cleanly.")
    sys.exit(0)

signal.signal(signal.SIGINT, cleanup)
signal.signal(signal.SIGTERM, cleanup)

def main():
    print("=" * 70)
    print("   GKE Distributed Twin: Local Cyber-Physical Mesh Launcher")
    print("=" * 70)

    # 1. Start Spatial RF Broker
    print("[1/4] Spawning Spatial RF Broker on port 9050...")
    broker_p = subprocess.Popen([
        sys.executable,
        os.path.join(BASE_DIR, "spatial_broker", "server.py")
    ])
    processes.append(broker_p)
    time.sleep(1.0)

    # 2. Start Root Sink & Observation Portal
    print("[2/4] Spawning Root Sink & Observation Cockpit on port 9000...")
    sink_p = subprocess.Popen([
        sys.executable,
        os.path.join(BASE_DIR, "sink", "server.py")
    ])
    processes.append(sink_p)
    time.sleep(1.0)

    # 3. Spawn 16 Sensor Nodes across 4 Sectors
    print("[3/4] Spawning 16 Distributed Sensor Nodes across 4 Sectors...")
    port_counter = 8101
    node_idx = 1
    
    # Pre-calculated deterministic grid coordinates for balanced distribution
    coords = [
        # NW Sector
        ("sector-nw", 18.0, 20.0), ("sector-nw", 35.0, 22.0),
        ("sector-nw", 22.0, 38.0), ("sector-nw", 38.0, 40.0),
        # NE Sector
        ("sector-ne", 62.0, 22.0), ("sector-ne", 80.0, 20.0),
        ("sector-ne", 60.0, 40.0), ("sector-ne", 78.0, 38.0),
        # SW Sector
        ("sector-sw", 20.0, 62.0), ("sector-sw", 38.0, 60.0),
        ("sector-sw", 22.0, 80.0), ("sector-sw", 38.0, 78.0),
        # SE Sector
        ("sector-se", 62.0, 60.0), ("sector-se", 80.0, 62.0),
        ("sector-se", 60.0, 80.0), ("sector-se", 78.0, 80.0),
    ]

    for sec, x, y in coords:
        node_id = f"sensor-{sec.replace('sector-', '')}-{node_idx:02d}"
        env = os.environ.copy()
        env["NODE_ID"] = node_id
        env["NAMESPACE"] = sec
        env["PORT"] = str(port_counter)
        env["COORD_X"] = str(x)
        env["COORD_Y"] = str(y)
        env["RADIUS_METERS"] = "35.0"
        env["INITIAL_ENERGY_JOULES"] = "10.0"
        env["BROKER_URL"] = "http://127.0.0.1:9050"
        env["SINK_URL"] = "http://127.0.0.1:9000"
        env["SINK_X"] = "50.0"
        env["SINK_Y"] = "50.0"
        env["EPOCH_INTERVAL_SEC"] = "3.0"

        p = subprocess.Popen([
            sys.executable,
            os.path.join(BASE_DIR, "sensor", "node.py")
        ], env=env)
        processes.append(p)
        port_counter += 1
        node_idx += 1

    time.sleep(2.0)

    # 4. Start Autonomic Gemini Operator
    print("[4/4] Spawning Autonomic Gemini AI Operator...")
    op_p = subprocess.Popen([
        sys.executable,
        os.path.join(BASE_DIR, "operator", "gemini_operator.py")
    ])
    processes.append(op_p)

    print("\n" + "=" * 70)
    print(" ✅ DISTRIBUTED MESH IS LIVE AND AGGREGATING!")
    print(" 📊 Open Observation Cockpit: http://localhost:9000")
    print(" 🌐 Spatial Broker API:       http://localhost:9050/api/nodes")
    print(" ⚡ Root Sink Telemetry:      http://localhost:9000/api/telemetry")
    print("=" * 70)
    print("Press Ctrl+C to terminate all nodes and servers.\n")

    try:
        while True:
            time.sleep(1.0)
    except KeyboardInterrupt:
        cleanup()

if __name__ == "__main__":
    main()
