"""
Spatial RF Broker and Wireless Collision Emulator
Tracks physical coordinates (X, Y) of sensor pods, resolves neighbor sets,
and arbitrates wireless collisions based on carrier sense overlap.
"""
import http.server
import socketserver
import json
import urllib.parse
import math
import time
import threading
from typing import Dict, List, Tuple

PORT = 9050

class SpatialRegistry:
    def __init__(self):
        self.lock = threading.Lock()
        # node_id -> dict
        self.nodes: Dict[str, dict] = {}
        # Active transmissions window for collision detection:
        # target_node_id -> list of (transmitter_id, tx_start_time, tx_duration_sec)
        self.active_transmissions: Dict[str, List[Tuple[str, float, float]]] = {}
        self.collision_events_total = 0

    def register(self, data: dict):
        with self.lock:
            node_id = data["node_id"]
            self.nodes[node_id] = {
                "node_id": node_id,
                "namespace": data.get("namespace", "default"),
                "ip": data.get("ip", "127.0.0.1"),
                "port": int(data.get("port", 8000)),
                "x": float(data.get("x", 0.0)),
                "y": float(data.get("y", 0.0)),
                "radius": float(data.get("radius", 35.0)),
                "initial_energy": float(data.get("initial_energy", 10.0)),
                "last_seen": time.time(),
                "is_alive": True,
                "role": "LEAF"
            }
            return self.nodes[node_id]

    def update_status(self, node_id: str, is_alive: bool, energy: float, role: str):
        with self.lock:
            if node_id in self.nodes:
                self.nodes[node_id]["is_alive"] = is_alive
                self.nodes[node_id]["residual_energy"] = energy
                self.nodes[node_id]["role"] = role
                self.nodes[node_id]["last_seen"] = time.time()

    def get_neighbors(self, node_id: str, radius: float = None) -> List[dict]:
        with self.lock:
            if node_id not in self.nodes:
                return []
            
            origin = self.nodes[node_id]
            ox, oy = origin["x"], origin["y"]
            r = radius if radius is not None else origin["radius"]
            
            neighbors = []
            now = time.time()
            for other_id, other in self.nodes.items():
                if other_id == node_id:
                    continue
                if not other["is_alive"]:
                    continue
                # Heartbeat check: considered offline if quiet for > 30s
                if now - other["last_seen"] > 45:
                    continue
                
                dx = other["x"] - ox
                dy = other["y"] - oy
                dist = math.hypot(dx, dy)
                
                if dist <= r:
                    # Synthetic RSSI calculation (Log-distance path loss)
                    # RSSI(d) = P_tx - 10 * n * log10(d)
                    path_loss = 20 * math.log10(max(1.0, dist))
                    rssi = round(-30.0 - path_loss, 1)
                    
                    neighbors.append({
                        "node_id": other_id,
                        "namespace": other["namespace"],
                        "ip": other["ip"],
                        "port": other["port"],
                        "x": other["x"],
                        "y": other["y"],
                        "distance": round(dist, 2),
                        "rssi": rssi,
                        "role": other["role"]
                    })
            # Sort by distance
            neighbors.sort(key=lambda n: n["distance"])
            return neighbors

    def arbitrate_transmission(self, transmitter_id: str, receiver_id: str, duration_sec: float = 0.05) -> bool:
        """
        Carrier Sense Multiple Access (CSMA) Collision Emulation.
        Returns True if successful, False if a collision corrupted the packet.
        """
        with self.lock:
            now = time.time()
            # Clean old transmissions
            if receiver_id not in self.active_transmissions:
                self.active_transmissions[receiver_id] = []
            
            self.active_transmissions[receiver_id] = [
                (tx, start, dur) for tx, start, dur in self.active_transmissions[receiver_id]
                if (now - start) < dur
            ]
            
            # Check for overlapping transmissions to the same receiver or in collision zone
            overlap = False
            for active_tx, start, dur in self.active_transmissions[receiver_id]:
                if active_tx != transmitter_id:
                    overlap = True
                    break
            
            if overlap:
                self.collision_events_total += 1
                return False  # Collision!
            
            # Record current transmission
            self.active_transmissions[receiver_id].append((transmitter_id, now, duration_sec))
            return True


registry = SpatialRegistry()

class SpatialBrokerHandler(http.server.SimpleHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length).decode("utf-8") if length > 0 else "{}"
        try:
            data = json.loads(body)
        except Exception:
            data = {}

        if self.path == "/api/register":
            res = registry.register(data)
            self._send_json(200, {"status": "REGISTERED", "node": res})
        elif self.path == "/api/heartbeat":
            registry.update_status(
                data.get("node_id"),
                data.get("is_alive", True),
                data.get("residual_energy", 10.0),
                data.get("role", "LEAF")
            )
            self._send_json(200, {"status": "HEARTBEAT_ACK"})
        elif self.path == "/api/tx_intent":
            # Transmitter requests channel access
            success = registry.arbitrate_transmission(
                data.get("transmitter_id"),
                data.get("receiver_id"),
                float(data.get("duration_sec", 0.05))
            )
            self._send_json(200, {
                "permitted": success,
                "reason": "CHANNEL_CLEAR" if success else "COLLISION_DETECTED"
            })
        else:
            self._send_json(404, {"error": "Not Found"})

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qs(parsed.query)

        if parsed.path == "/api/neighbors":
            node_id = params.get("node_id", [""])[0]
            radius = float(params.get("radius", [0])[0]) if "radius" in params else None
            neighbors = registry.get_neighbors(node_id, radius)
            self._send_json(200, {"node_id": node_id, "neighbors": neighbors, "count": len(neighbors)})
        elif parsed.path == "/api/nodes":
            with registry.lock:
                nodes_copy = list(registry.nodes.values())
            self._send_json(200, {
                "nodes": nodes_copy,
                "total": len(nodes_copy),
                "collisions_total": registry.collision_events_total
            })
        elif parsed.path == "/healthz":
            self._send_json(200, {"status": "HEALTHY", "service": "spatial-rf-broker"})
        else:
            self._send_json(404, {"error": "Not Found"})

    def _send_json(self, code: int, payload: dict):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(payload).encode("utf-8"))

    def log_message(self, format, *args):
        pass  # Quiet logging

def run_server(port=PORT):
    with socketserver.ThreadingTCPServer(("", port), SpatialBrokerHandler) as httpd:
        httpd.allow_reuse_address = True
        print(f"[Spatial Broker] Running on port {port}...")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass

if __name__ == "__main__":
    run_server()
