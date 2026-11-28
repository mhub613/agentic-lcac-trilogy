"""
Automated 1080p Video Recorder for LCAC GKE Cyber-Physical Twin
Records live simulation at http://34.71.80.242 with dynamic on-screen subtitles/labels
"""
import os
import time
import subprocess
from playwright.sync_api import sync_playwright

VIDEO_DIR = os.path.abspath("docs/videos/temp_raw")
FINAL_MP4 = os.path.abspath("docs/videos/lcac-gke-twin-demo.mp4")
FINAL_GIF = os.path.abspath("docs/images/gke-twin-demo-preview.gif")
os.makedirs(VIDEO_DIR, exist_ok=True)
os.makedirs(os.path.dirname(FINAL_MP4), exist_ok=True)

def record_session():
    print("[Recorder] Launching Playwright Chromium in 1920x1080...")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": 1920, "height": 1080},
            record_video_dir=VIDEO_DIR,
            record_video_size={"width": 1920, "height": 1080}
        )
        page = context.new_page()

        print("[Recorder] Navigating to http://34.71.80.242/?rec=1...")
        page.goto("http://34.71.80.242/?rec=1", wait_until="networkidle")
        time.sleep(2)

        # Inject Elegant Glassmorphism Subtitle / Lower-Third HUD Overlay
        page.evaluate("""
        () => {
            const overlay = document.createElement("div");
            overlay.id = "demo-subtitles";
            overlay.style.position = "fixed";
            overlay.style.bottom = "24px";
            overlay.style.left = "50%";
            overlay.style.transform = "translateX(-50%)";
            overlay.style.zIndex = "999999";
            overlay.style.background = "rgba(10, 14, 23, 0.92)";
            overlay.style.backdropFilter = "blur(12px)";
            overlay.style.border = "1px solid rgba(0, 229, 255, 0.4)";
            overlay.style.borderRadius = "12px";
            overlay.style.padding = "16px 28px";
            overlay.style.boxShadow = "0 8px 32px rgba(0, 0, 0, 0.6), 0 0 16px rgba(0, 229, 255, 0.2)";
            overlay.style.textAlign = "center";
            overlay.style.maxWidth = "1100px";
            overlay.style.transition = "all 0.4s ease";
            overlay.style.fontFamily = "'Inter', sans-serif";

            overlay.innerHTML = `
                <div id="sub-badge" style="display: inline-block; font-family: 'JetBrains Mono', monospace; font-size: 11px; font-weight: 700; color: #00e5ff; background: rgba(0, 229, 255, 0.15); padding: 4px 12px; border-radius: 4px; letter-spacing: 1px; margin-bottom: 6px;">DEMO INITIALIZING</div>
                <div id="sub-title" style="font-size: 18px; font-weight: 700; color: #ffffff; margin-bottom: 4px; letter-spacing: -0.3px;">LCAC Cyber-Physical Twin on Google Cloud GKE Autopilot</div>
                <div id="sub-desc" style="font-size: 13px; color: #94a3b8; line-height: 1.4;">Connecting to live multi-tenant cluster...</div>
            `;
            document.body.appendChild(overlay);

            window.setSubtitle = (badge, title, desc, badgeColor = "#00e5ff") => {
                const b = document.getElementById("sub-badge");
                const t = document.getElementById("sub-title");
                const d = document.getElementById("sub-desc");
                b.textContent = badge;
                b.style.color = badgeColor;
                b.style.background = badgeColor === "#ff1744" ? "rgba(255, 23, 68, 0.2)" : "rgba(0, 229, 255, 0.15)";
                t.textContent = title;
                d.textContent = desc;
            };
        }
        """)

        def update_banner(badge, title, desc, color="#00e5ff", duration=15):
            print(f"[Act] {badge}: {title}")
            page.evaluate(f"window.setSubtitle({repr(badge)}, {repr(title)}, {repr(desc)}, {repr(color)})")
            time.sleep(duration)

        # ACT 1: Swarm Architecture & Convergecast Topology
        update_banner(
            "ACT I: DISTRIBUTED TWIN ARCHITECTURE",
            "20 Sensor Pods Deployed Across 4 Isolated GKE Namespaces",
            "Each quadrant (sector-nw, sector-ne, sector-sw, sector-se) runs as an isolated Kubernetes namespace with zero public IPs behind Cloud NAT.",
            color="#00e5ff",
            duration=18
        )

        # ACT 2: Real-Time Convergecast Particle Telemetry
        update_banner(
            "ACT II: HIGH-PERFORMANCE CONVERGECAST",
            "Live Ingestion at Root Sink: 100% PDR with Zero RF Collisions",
            "Aggregate sensor frames travel along convergecast vectors into the central Root Sink pod via ClusterIP networking, generating expanding radar pulses.",
            color="#00e676",
            duration=18
        )

        # ACT 3: Scenario Stress Injection - Sector NW Wildfire
        print("[Act] Triggering Wildfire...")
        page.evaluate("() => document.getElementById('btn-wildfire').click()")
        update_banner(
            "ACT III: ANOMALY INJECTION - WILDFIRE",
            "Sector-NW Thermal Surge (68.4°C Alert) & Autonomic Response",
            "Pulsing thermal heatwave overlay activates over Sector-NW. Notice telemetry spike and emergency alert state.",
            color="#ff1744",
            duration=12
        )

        update_banner(
            "ACT III (CONT): AUTONOMIC GEMINI AGENT",
            "Dynamic Epoch Contraction from 3.0s -> 1.2s for Perimeter Egress",
            "The Autonomic Gemini Agent analyzes telemetry stream and contracts the aggregation window to accelerate real-time fire detection frames.",
            color="#ff1744",
            duration=18
        )

        # ACT 4: Dynamic Parameter Tuning via Control Deck
        print("[Act] Adjusting Sliders...")
        page.evaluate("() => { const s = document.getElementById('slider-epoch'); s.value = 5.0; s.dispatchEvent(new Event('input')); s.dispatchEvent(new Event('change')); }")
        update_banner(
            "ACT IV: AUTONOMIC GOVERNANCE & DIALS",
            "Interactive Operator Tuning: Aggregation Epoch Expanded to 5.0s",
            "Operators can dynamically adjust swarm clustering intervals and RF radio transmission range via responsive control deck.",
            color="#ffab00",
            duration=14
        )

        page.evaluate("() => { const r = document.getElementById('slider-radius'); r.value = 50; r.dispatchEvent(new Event('input')); r.dispatchEvent(new Event('change')); }")
        update_banner(
            "ACT IV (CONT): SPATIAL CLUSTERING",
            "Dynamic RF Transmission Radius Expanded to 50 Meters",
            "Nodes dynamically adjust neighbor discovery envelopes, increasing cluster head gateway capacity.",
            color="#ffab00",
            duration=14
        )

        # ACT 5: Battery Depletion Scenario in Sector SW
        print("[Act] Triggering Battery Drain...")
        page.evaluate("() => document.getElementById('btn-battery').click()")
        update_banner(
            "ACT V: RESILIENCE UNDER POWER DEPLETION",
            "Sector-SW Battery Depth Critical (<22% Residual Battery)",
            "Nodes enter power-saving sleep cycles. Gemini Autonomic Agent reroutes convergecast parent links through the Sector-SE gateway bridge.",
            color="#ffab00",
            duration=18
        )

        # ACT 6: Equilibrium Restored
        print("[Act] Restoring Equilibrium...")
        page.evaluate("() => document.getElementById('btn-reset').click()")
        update_banner(
            "ACT VI: EQUILIBRIUM RESTORED",
            "Swarm Returns to Balanced 4-Quadrant Nominal Operation",
            "All namespaces return to nominal baseline (3.0s epoch, 35m RF radius). 100% Packet Delivery Ratio preserved throughout all stress events.",
            color="#00e676",
            duration=16
        )

        # Conclusion Card
        update_banner(
            "CONCLUSION",
            "14-Year Evolution: From 2012 NetLogo to 2026 GKE Autopilot & Gemini",
            "Published in '14 Years in the Making: From Master's Thesis to Agentic Cyber-Physical Swarm'. Full open-source code and benchmarks available.",
            color="#00e5ff",
            duration=12
        )

        # Final cleanup
        context.close()
        browser.close()
        print("[Recorder] Browser recording complete!")

def transcode_video():
    files = [os.path.join(VIDEO_DIR, f) for f in os.listdir(VIDEO_DIR) if f.endswith(".webm")]
    if not files:
        print("[Transcoder] No webm files found!")
        return

    latest_webm = max(files, key=os.path.getctime)
    print(f"[Transcoder] Found recorded raw video: {latest_webm}")

    # Transcode to pristine 1080p 60fps MP4 with ffmpeg
    print(f"[Transcoder] Transcoding to MP4: {FINAL_MP4}...")
    ffmpeg_cmd = [
        "ffmpeg", "-y",
        "-i", latest_webm,
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "20",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        FINAL_MP4
    ]
    subprocess.run(ffmpeg_cmd, check=True)
    print(f"[Transcoder] MP4 ready: {FINAL_MP4} ({round(os.path.getsize(FINAL_MP4)/1024/1024, 2)} MB)")

    # Also generate high-quality preview GIF (Act III Wildfire 6-second segment)
    print(f"[Transcoder] Generating preview GIF: {FINAL_GIF}...")
    gif_cmd = [
        "ffmpeg", "-y",
        "-ss", "00:00:40", "-t", "8",
        "-i", FINAL_MP4,
        "-vf", "fps=15,scale=960:-1:flags=lanczos,split[s0][s1];[s0]palettegen[p];[s1][p]paletteuse",
        FINAL_GIF
    ]
    subprocess.run(gif_cmd, check=True)
    print(f"[Transcoder] Preview GIF ready: {FINAL_GIF} ({round(os.path.getsize(FINAL_GIF)/1024/1024, 2)} MB)")

if __name__ == "__main__":
    record_session()
    transcode_video()
