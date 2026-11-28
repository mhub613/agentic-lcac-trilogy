"""
Autonomic Gemini AI Operator
Monitors GKE cluster health, detects thermal wildfire hazards and battery degradation,
and calls Gemini Flash to recommend dynamic sector policy reconfigurations.
"""
import urllib.request
import json
import time
import os

SINK_URL = os.environ.get("SINK_URL", "http://127.0.0.1:9000")
BROKER_URL = os.environ.get("BROKER_URL", "http://127.0.0.1:9050")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
EVAL_INTERVAL = float(os.environ.get("OPERATOR_INTERVAL_SEC", "15.0"))

def fetch_json(url: str) -> dict:
    try:
        with urllib.request.urlopen(url, timeout=3.0) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        return {"error": str(e)}

def evaluate_with_gemini(sector: str, stats: dict, nodes_in_sector: list) -> dict:
    """
    Calls Gemini API with structured prompt to analyze sector health.
    If GEMINI_API_KEY is not configured, provides a deterministic rule-based fallback.
    """
    alive_count = sum(1 for n in nodes_in_sector if n.get("is_alive", True))
    total_count = len(nodes_in_sector)
    mean_temp = stats.get("mean_temp", 25.0)

    prompt = (
        f"You are the Autonomic GKE Swarm Controller for an LCAC Wireless Sensor Network.\n"
        f"Sector '{sector}' Telemetry:\n"
        f"- Active Nodes: {alive_count}/{total_count}\n"
        f"- Mean Temperature: {mean_temp:.1f} C\n"
        f"- Convergecast Frames Ingested: {stats.get('frames', 0)}\n\n"
        f"Analyze if this sector requires parameter adjustments (e.g., duty cycle sleep, aggregation epoch, radius).\n"
        f"Respond in pure JSON with keys: 'status', 'hazard_level', 'action', 'recommended_epoch_sec', 'reasoning'."
    )

    if GEMINI_API_KEY:
        try:
            from google import genai
            client = genai.Client(api_key=GEMINI_API_KEY)
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config={"response_mime_type": "application/json"}
            )
            return json.loads(response.text)
        except Exception as e:
            print(f"[Gemini Operator] API call failed: {e}. Using calibrated fallback.")

    # Calibrated Autonomous Rule-based Fallback
    if mean_temp > 35.0:
        return {
            "status": "CRITICAL_WILDFIRE",
            "hazard_level": "HIGH",
            "action": "ACCELERATE_CONVERGECAST",
            "recommended_epoch_sec": 1.5,
            "reasoning": f"Thermal gradient elevated ({mean_temp:.1f} C). Prioritizing high-frequency smoke propagation warnings."
        }
    elif alive_count < (total_count * 0.6) and total_count > 0:
        return {
            "status": "BATTERY_PRESERVATION",
            "hazard_level": "MODERATE",
            "action": "EXTEND_DUTY_CYCLE_SLEEP",
            "recommended_epoch_sec": 6.0,
            "reasoning": f"Sector node mortality reached 40%. Slowing aggregation cycle to conserve residual Joules."
        }
    else:
        return {
            "status": "NOMINAL",
            "hazard_level": "LOW",
            "action": "MAINTAIN_POLICY",
            "recommended_epoch_sec": 3.0,
            "reasoning": "Energy dissipation and thermal gradients within optimal operating envelope."
        }

def run_operator():
    print(f"[Autonomic Operator] Monitoring GKE Twin (Sink: {SINK_URL}, Broker: {BROKER_URL})...")
    while True:
        try:
            sink_data = fetch_json(f"{SINK_URL}/api/telemetry")
            broker_data = fetch_json(f"{BROKER_URL}/api/nodes")

            all_nodes = broker_data.get("nodes", [])
            sectors = sink_data.get("sector_breakdown", {})

            print(f"\n--- [Autonomic Health Cycle] Epoch: {sink_data.get('epoch', 0)} | Uptime: {sink_data.get('uptime_seconds', 0)}s ---")
            for sector_name, stats in sectors.items():
                nodes_in_sec = [n for n in all_nodes if n.get("namespace") == sector_name]
                analysis = evaluate_with_gemini(sector_name, stats, nodes_in_sec)
                print(f"[{sector_name}] Status: {analysis.get('status')} | Action: {analysis.get('action')} (Epoch: {analysis.get('recommended_epoch_sec')}s)")
                print(f"  Reason: {analysis.get('reasoning')}")

        except Exception as e:
            print(f"[Autonomic Operator] Cycle error: {e}")

        time.sleep(EVAL_INTERVAL)

if __name__ == "__main__":
    run_operator()
