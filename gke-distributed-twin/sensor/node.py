"""
Sensor Node Container Runtime
Simulates an independent physical WSN node running LCAC State Machine,
Heinzelman battery depletion, local environmental sensing, and convergecast forwarding.
"""
import http.server
import socketserver
import json
import urllib.request
import urllib.parse
import os
import sys
import time
import math
import random
import threading

# Dynamic path resolution to import core modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from core.energy import RadioEnergyEngine

# Configuration via Environment Variables (Kubernetes Spec)
NODE_ID = os.environ.get("NODE_ID", f"sensor-{random.randint(100, 999)}")
NAMESPACE = os.environ.get("NAMESPACE", "sector-nw")
PORT = int(os.environ.get("PORT", "8100"))
COORD_X = float(os.environ.get("COORD_X", str(random.uniform(10.0, 90.0))))
COORD_Y = float(os.environ.get("COORD_Y", str(random.uniform(10.0, 90.0))))
RADIUS = float(os.environ.get("RADIUS_METERS", "35.0"))
INITIAL_ENERGY = float(os.environ.get("INITIAL_ENERGY_JOULES", "10.0"))
BROKER_URL = os.environ.get("BROKER_URL", "http://127.0.0.1:9050")
SINK_URL = os.environ.get("SINK_URL", "http://127.0.0.1:9000")
SINK_X = float(os.environ.get("SINK_X", "50.0"))
SINK_Y = float(os.environ.get("SINK_Y", "50.0"))
EPOCH_INTERVAL = float(os.environ.get("EPOCH_INTERVAL_SEC", "3.0"))

class SensorState:
    def __init__(self):
        self.node_id = NODE_ID
        self.namespace = NAMESPACE
        self.x = COORD_X
        self.y = COORD_Y
        self.radius = RADIUS
        self.energy = RadioEnergyEngine(INITIAL_ENERGY)
        
        self.epoch = 0
        self.role = "LEAF"  # "LEAF", "CLUSTER_HEAD", "GATEWAY"
        self.parent_endpoint = None  # (ip, port, node_id)
        self.neighbors = []
        self.received_child_records = []
        self.lock = threading.Lock()
        
        # Telemetry counters
        self.packets_transmitted = 0
        self.packets_received = 0
        self.collisions_encountered = 0
        self.dist_to_sink = math.hypot(self.x - SINK_X, self.y - SINK_Y)
        
        # Environmental reading
        self.temperature_c = 24.0 + random.uniform(-1.5, 1.5)

state = SensorState()

def http_post(url: str, data: dict, timeout=2.0) -> dict:
    try:
        req = urllib.request.Request(
            url,
            data=json.dumps(data).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        return {"error": str(e)}

def http_get(url: str, timeout=2.0) -> dict:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        return {"error": str(e)}

class SensorHandler(http.server.SimpleHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length).decode("utf-8") if length > 0 else "{}"
        try:
            data = json.loads(body)
        except Exception:
            data = {}

        if self.path == "/api/convergecast/packet":
            if not state.energy.is_alive:
                self._send_json(503, {"error": "BATTERY_DEPLETED"})
                return

            with state.lock:
                # Deduct RX energy
                state.energy.consume_rx(payload_bits=256)
                state.packets_received += 1
                state.received_child_records.append(data)

            self._send_json(200, {"status": "ACK", "receiver": NODE_ID})
        else:
            self._send_json(404, {"error": "Not Found"})

    def do_GET(self):
        if self.path == "/healthz":
            if state.energy.is_alive:
                self._send_json(200, {
                    "status": "HEALTHY",
                    "node_id": NODE_ID,
                    "energy_percent": round(state.energy.percentage, 1),
                    "role": state.role
                })
            else:
                self._send_json(503, {"status": "BATTERY_DEPLETED", "node_id": NODE_ID})
        elif self.path == "/metrics":
            # Prometheus scraping format
            lines = [
                f'wsn_sensor_battery_remaining_joules{{node_id="{NODE_ID}",namespace="{NAMESPACE}"}} {state.energy.residual_joules:.6f}',
                f'wsn_sensor_packets_transmitted_total{{node_id="{NODE_ID}",namespace="{NAMESPACE}"}} {state.packets_transmitted}',
                f'wsn_sensor_packets_received_total{{node_id="{NODE_ID}",namespace="{NAMESPACE}"}} {state.packets_received}',
                f'wsn_sensor_collisions_total{{node_id="{NODE_ID}",namespace="{NAMESPACE}"}} {state.collisions_encountered}',
                f'wsn_sensor_temperature_celsius{{node_id="{NODE_ID}",namespace="{NAMESPACE}"}} {state.temperature_c:.2f}',
            ]
            payload = "\n".join(lines) + "\n"
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; version=0.0.4")
            self.end_headers()
            self.wfile.write(payload.encode("utf-8"))
        else:
            self._send_json(404, {"error": "Not Found"})

    def _send_json(self, code: int, payload: dict):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(payload).encode("utf-8"))

    def log_message(self, format, *args):
        pass

def sensor_worker_loop():
    """
    Background LCAC Execution Loop:
    1. Register with broker
    2. Refresh neighbor list
    3. Determine Role (Gateway if closest to sink, Cluster Head, or Leaf)
    4. Aggregate & transmit convergecast frames upstream
    5. Deduct radio battery
    """
    time.sleep(1.0) # Grace period for servers to boot
    
    # Register with broker
    reg_resp = http_post(f"{BROKER_URL}/api/register", {
        "node_id": NODE_ID,
        "namespace": NAMESPACE,
        "ip": "127.0.0.1",
        "port": PORT,
        "x": COORD_X,
        "y": COORD_Y,
        "radius": RADIUS,
        "initial_energy": INITIAL_ENERGY
    })
    print(f"[{NODE_ID}] Registered at ({COORD_X}, {COORD_Y}): {reg_resp.get('status')}")

    while state.energy.is_alive:
        try:
            state.epoch += 1
            # 1. Idle listening battery drain
            state.energy.consume_idle(EPOCH_INTERVAL)
            
            # 2. Query neighbors from broker
            n_resp = http_get(f"{BROKER_URL}/api/neighbors?node_id={NODE_ID}&radius={RADIUS}")
            neighbors = n_resp.get("neighbors", [])
            with state.lock:
                state.neighbors = neighbors
                
            # 3. Determine LCAC Role & Parent
            # If distance to sink <= radius, can transmit directly to sink as Gateway!
            can_reach_sink = (state.dist_to_sink <= RADIUS)
            
            if can_reach_sink:
                state.role = "GATEWAY"
                target_dest = "SINK"
                target_url = f"{SINK_URL}/api/convergecast/frame"
                target_dist = state.dist_to_sink
            elif neighbors:
                # Find neighbor closer to sink with highest energy
                candidates = [n for n in neighbors if math.hypot(n["x"] - SINK_X, n["y"] - SINK_Y) < state.dist_to_sink]
                if candidates:
                    parent = candidates[0]
                    state.role = "LEAF"
                    target_dest = parent["node_id"]
                    target_url = f"http://{parent['ip']}:{parent['port']}/api/convergecast/packet"
                    target_dist = parent["distance"]
                else:
                    state.role = "CLUSTER_HEAD"
                    target_dest = None
                    target_url = None
                    target_dist = 0
            else:
                state.role = "ISOLATED"
                target_dest = None
                target_url = None
                target_dist = 0

            # 4. Synthesize local environmental data
            state.temperature_c += random.uniform(-0.2, 0.2)
            
            # 5. Pack aggregate frame
            with state.lock:
                child_records = list(state.received_child_records)
                state.received_child_records.clear()

            aggregated_nodes = [NODE_ID] + [c.get("source_node_id") for c in child_records if "source_node_id" in c]
            frame_payload = {
                "frame_id": f"{NODE_ID}-ep{state.epoch}",
                "epoch": state.epoch,
                "source_node_id": NODE_ID,
                "source_sector": NAMESPACE,
                "aggregated_nodes": aggregated_nodes,
                "mean_temperature_c": round(state.temperature_c, 2),
                "hop_count": 1 if can_reach_sink else 2,
                "residual_energy_joules": round(state.energy.residual_joules, 4)
            }

            # 6. Transmit if we have a destination
            if target_url and target_dest:
                # Arbitrate with Broker for RF Collision
                tx_intent = http_post(f"{BROKER_URL}/api/tx_intent", {
                    "transmitter_id": NODE_ID,
                    "receiver_id": target_dest,
                    "duration_sec": 0.04
                })
                
                if tx_intent.get("permitted", True):
                    # Transmit packet
                    post_res = http_post(target_url, frame_payload, timeout=1.5)
                    # Deduct TX energy
                    state.energy.consume_tx(payload_bits=256 * max(1, len(aggregated_nodes)), distance_meters=target_dist)
                    state.packets_transmitted += 1
                else:
                    # Collision!
                    state.collisions_encountered += 1
                    # Small backoff
                    time.sleep(random.uniform(0.02, 0.08))

            # 7. Heartbeat to broker
            http_post(f"{BROKER_URL}/api/heartbeat", {
                "node_id": NODE_ID,
                "is_alive": state.energy.is_alive,
                "residual_energy": round(state.energy.residual_joules, 4),
                "role": state.role
            })

        except Exception as e:
            pass

        time.sleep(EPOCH_INTERVAL)

    print(f"[{NODE_ID}] BATTERY DEPLETED! Residual energy: {state.energy.residual_joules:.6f} J.")
    http_post(f"{BROKER_URL}/api/heartbeat", {
        "node_id": NODE_ID,
        "is_alive": False,
        "residual_energy": 0.0,
        "role": "DEPLETED"
    })

def run_sensor(port=PORT):
    # Start background execution loop
    worker = threading.Thread(target=sensor_worker_loop, daemon=True)
    worker.start()

    with socketserver.ThreadingTCPServer(("", port), SensorHandler) as httpd:
        httpd.allow_reuse_address = True
        print(f"[{NODE_ID}] Sensor listening on port {port}...")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass

if __name__ == "__main__":
    run_sensor()
