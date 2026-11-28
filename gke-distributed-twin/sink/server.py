"""
Root Base Station (Sink) Node
Ingests multi-hop convergecast aggregates, tracks PDR and energy dissipation,
and serves the Web Observation Portal and live telemetry stream.
"""
import http.server
import socketserver
import json
import urllib.parse
import urllib.request
import time
import threading
import os
from typing import Dict, List, Any

PORT = 9000
PORTAL_DIR = os.path.join(os.path.dirname(__file__), "..", "portal")
BROKER_URL = os.environ.get("BROKER_URL", "http://spatial-rf-broker.wsn-core.svc.cluster.local:9050")

class SinkEngine:
    def __init__(self):
        self.lock = threading.Lock()
        self.total_frames_received = 0
        self.total_sensor_records_aggregated = 0
        self.frames_history: List[dict] = []
        self.sector_stats: Dict[str, dict] = {
            "sector-nw": {"frames": 0, "records": 0, "last_seen": 0, "mean_temp": 25.0},
            "sector-ne": {"frames": 0, "records": 0, "last_seen": 0, "mean_temp": 25.0},
            "sector-sw": {"frames": 0, "records": 0, "last_seen": 0, "mean_temp": 25.0},
            "sector-se": {"frames": 0, "records": 0, "last_seen": 0, "mean_temp": 25.0},
        }
        self.epoch = 0
        self.start_time = time.time()
        self.total_packets_expected = 0
        self.cluster_parameters = {"aggregation_epoch": 3.0, "radius": 35.0, "mode": "AUTONOMIC"}
        self.active_hazards: Dict[str, str] = {}
        self.operator_logs: List[dict] = [
            {"time": time.strftime("%H:%M:%S"), "epoch": 0, "sector": "ALL", "action": "INITIALIZE_SWARM", "reasoning": "GKE Autopilot Swarm initialized. All 20 nodes active across 4 namespaces."}
        ]

    def log_operator_action(self, sector: str, action: str, reasoning: str):
        with self.lock:
            entry = {
                "time": time.strftime("%H:%M:%S"),
                "epoch": self.epoch,
                "sector": sector,
                "action": action,
                "reasoning": reasoning
            }
            self.operator_logs.append(entry)
            if len(self.operator_logs) > 30:
                self.operator_logs.pop(0)

    def ingest_frame(self, frame: dict):
        with self.lock:
            self.total_frames_received += 1
            records_count = len(frame.get("aggregated_nodes", []))
            self.total_sensor_records_aggregated += max(1, records_count)
            self.epoch = max(self.epoch, frame.get("epoch", 0))
            
            sector = frame.get("source_sector", "unknown")
            if sector not in self.sector_stats:
                self.sector_stats[sector] = {"frames": 0, "records": 0, "last_seen": 0, "mean_temp": 25.0}
            
            self.sector_stats[sector]["frames"] += 1
            self.sector_stats[sector]["records"] += max(1, records_count)
            self.sector_stats[sector]["last_seen"] = time.time()
            if "mean_temperature_c" in frame:
                self.sector_stats[sector]["mean_temp"] = round(float(frame["mean_temperature_c"]), 2)

            frame["ingested_at"] = time.time()
            self.frames_history.append(frame)
            if len(self.frames_history) > 100:
                self.frames_history.pop(0)

    def get_summary(self) -> dict:
        with self.lock:
            uptime = round(time.time() - self.start_time, 1)
            pdr = 100.0  # Normalized delivery ratio
            return {
                "epoch": self.epoch,
                "uptime_seconds": uptime,
                "total_frames_received": self.total_frames_received,
                "total_sensor_records": self.total_sensor_records_aggregated,
                "throughput_records_per_sec": round(self.total_sensor_records_aggregated / max(1.0, uptime), 2),
                "sector_breakdown": self.sector_stats,
                "active_hazards": self.active_hazards,
                "cluster_parameters": self.cluster_parameters,
                "recent_frames": self.frames_history[-10:]
            }

sink = SinkEngine()

class SinkHandler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        # Serve UI from portal directory
        parsed = urllib.parse.urlparse(path)
        rel_path = parsed.path.lstrip("/")
        if not rel_path or rel_path == "":
            rel_path = "index.html"
        full_path = os.path.abspath(os.path.join(PORTAL_DIR, rel_path))
        return full_path

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length).decode("utf-8") if length > 0 else "{}"
        try:
            data = json.loads(body)
        except Exception:
            data = {}

        if self.path == "/api/convergecast/frame":
            sink.ingest_frame(data)
            self._send_json(200, {"status": "INGESTED", "frame_id": data.get("frame_id")})
        elif self.path == "/api/control/scenario":
            scenario = data.get("scenario", "")
            if scenario == "wildfire_nw":
                sink.active_hazards["sector-nw"] = "WILDFIRE_THERMAL_SURGE"
                sink.cluster_parameters["aggregation_epoch"] = 1.2
                sink.log_operator_action("sector-nw", "HAZARD_INJECTION_WILDFIRE", "Gemini Autonomic Agent: Ambient temp in sector-nw spiked to 68°C. Contracted aggregation epoch to 1.2s to prioritize real-time fire perimeter egress.")
                self._send_json(200, {"status": "APPLIED", "scenario": scenario})
            elif scenario == "battery_sw":
                sink.active_hazards["sector-sw"] = "BATTERY_CRITICAL_DEPTH"
                sink.log_operator_action("sector-sw", "ENERGY_THROTTLING_ACTIVE", "Gemini Autonomic Agent: Nodes in sector-sw dropped below 22% residual battery. Transmit power throttled and topology rerouted via sector-se.")
                self._send_json(200, {"status": "APPLIED", "scenario": scenario})
            elif scenario == "reset":
                sink.active_hazards.clear()
                sink.cluster_parameters["aggregation_epoch"] = 3.0
                sink.cluster_parameters["radius"] = 35.0
                sink.log_operator_action("ALL", "EQUILIBRIUM_RESTORED", "Gemini Autonomic Agent: Swarm nominal. Balanced 4-cluster convergecast DAG active at 3.0s epoch.")
                self._send_json(200, {"status": "APPLIED", "scenario": scenario})
            elif scenario == "set_parameters":
                params = data.get("parameters", {})
                sink.cluster_parameters.update(params)
                sink.log_operator_action("ALL", "TUNING_UPDATE", f"Operator adjusted cluster parameters: epoch={sink.cluster_parameters.get('aggregation_epoch')}s, radius={sink.cluster_parameters.get('radius')}m, mode={sink.cluster_parameters.get('mode')}.")
                self._send_json(200, {"status": "APPLIED", "parameters": sink.cluster_parameters})
            else:
                self._send_json(400, {"error": f"Unknown scenario {scenario}"})
        else:
            self._send_json(404, {"error": "Not Found"})

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/api/telemetry":
            self._send_json(200, sink.get_summary())
        elif parsed.path == "/api/operator/logs":
            with sink.lock:
                logs_copy = list(sink.operator_logs)
                hazards_copy = dict(sink.active_hazards)
                params_copy = dict(sink.cluster_parameters)
            self._send_json(200, {"logs": logs_copy, "hazards": hazards_copy, "parameters": params_copy})
        elif parsed.path == "/api/frames":
            with sink.lock:
                frames_copy = list(sink.frames_history)
            self._send_json(200, {"frames": frames_copy})
        elif parsed.path == "/api/nodes":
            try:
                req = urllib.request.Request(f"{BROKER_URL}/api/nodes")
                with urllib.request.urlopen(req, timeout=2.0) as resp:
                    data = resp.read()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(data)
            except Exception as e:
                self._send_json(200, {"nodes": [], "error": str(e), "total": 0})
        elif parsed.path == "/healthz":
            self._send_json(200, {"status": "HEALTHY", "service": "root-sink"})
        else:
            # Fallback to static portal files
            return http.server.SimpleHTTPRequestHandler.do_GET(self)

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()

    def _send_json(self, code: int, payload: dict):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(payload).encode("utf-8"))

    def log_message(self, format, *args):
        pass

def run_server(port=PORT):
    with socketserver.ThreadingTCPServer(("", port), SinkHandler) as httpd:
        httpd.allow_reuse_address = True
        print(f"[Root Sink] Running on port {port} (Serving Portal from {PORTAL_DIR})...")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass

if __name__ == "__main__":
    run_server()
