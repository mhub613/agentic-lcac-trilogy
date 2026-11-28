// GKE Distributed Cyber-Physical Twin Observation Frontend
// High-Fidelity 60 FPS Convergecast Canvas & Autonomic Swarm Control Deck

const canvas = document.getElementById("topoCanvas");
const ctx = canvas.getContext("2d");

const SINK_X = 50.0;
const SINK_Y = 50.0;
const SINK_URL = window.location.origin;

let telemetryData = null;
let nodeData = [];
let operatorLogs = [];
let activeHazards = {};
let clusterParameters = { aggregation_epoch: 3.0, radius: 35.0, mode: "AUTONOMIC" };

// Animation state
let particles = [];
let sinkWaves = [];
let lastSpawnTime = 0;
let animationTime = 0;

function scaleCoord(val) {
  return (val / 100.0) * canvas.width;
}

// Particle constructor for convergecast packet flow
class PacketParticle {
  constructor(sourceX, sourceY, targetX, targetY, sector, isHazard) {
    this.sourceX = sourceX;
    this.sourceY = sourceY;
    this.targetX = targetX;
    this.targetY = targetY;
    this.sector = sector;
    this.isHazard = isHazard;
    this.progress = 0.0;
    this.speed = 0.012 + Math.random() * 0.008;
    this.trail = [];
  }

  update() {
    this.progress += this.speed;
    const currentX = this.sourceX + (this.targetX - this.sourceX) * this.progress;
    const currentY = this.sourceY + (this.targetY - this.sourceY) * this.progress;
    
    this.trail.push({ x: currentX, y: currentY, alpha: 1.0 });
    if (this.trail.length > 5) this.trail.shift();
    
    return this.progress < 1.0;
  }

  draw(context) {
    const currentX = this.sourceX + (this.targetX - this.sourceX) * this.progress;
    const currentY = this.sourceY + (this.targetY - this.sourceY) * this.progress;

    // Draw particle trail
    for (let i = 0; i < this.trail.length; i++) {
      const pt = this.trail[i];
      const alpha = (i / this.trail.length) * 0.4;
      context.beginPath();
      context.arc(pt.x, pt.y, 2, 0, Math.PI * 2);
      context.fillStyle = this.isHazard ? `rgba(255, 68, 68, ${alpha})` : `rgba(0, 229, 255, ${alpha})`;
      context.fill();
    }

    // Draw particle head
    context.beginPath();
    context.arc(currentX, currentY, this.isHazard ? 3.5 : 2.5, 0, Math.PI * 2);
    context.fillStyle = this.isHazard ? "#ff1744" : "#00e5ff";
    context.shadowColor = this.isHazard ? "#ff1744" : "#00e5ff";
    context.shadowBlur = 8;
    context.fill();
    context.shadowBlur = 0;
  }
}

class SinkWave {
  constructor(x, y) {
    this.x = x;
    this.y = y;
    this.radius = 12;
    this.maxRadius = 70;
    this.alpha = 0.8;
  }

  update() {
    this.radius += 1.2;
    this.alpha = Math.max(0, 0.8 * (1.0 - this.radius / this.maxRadius));
    return this.radius < this.maxRadius;
  }

  draw(context) {
    context.beginPath();
    context.arc(this.x, this.y, this.radius, 0, Math.PI * 2);
    context.strokeStyle = `rgba(0, 229, 255, ${this.alpha})`;
    context.lineWidth = 1.5;
    context.stroke();
  }
}

async function fetchTelemetry() {
  try {
    const tResp = await fetch("/api/telemetry");
    if (tResp.ok) {
      telemetryData = await tResp.json();
      if (telemetryData.active_hazards) activeHazards = telemetryData.active_hazards;
      if (telemetryData.cluster_parameters) clusterParameters = telemetryData.cluster_parameters;
      updateHUD();
    }
  } catch (e) {
    document.getElementById("connection-status").textContent = "OFFLINE / RECONNECTING";
  }

  try {
    const nResp = await fetch("/api/nodes");
    if (nResp.ok) {
      const data = await nResp.json();
      nodeData = data.nodes || [];
      document.getElementById("val-collisions").textContent = data.collisions_total || 0;
    }
  } catch (e) {}

  try {
    const lResp = await fetch("/api/operator/logs");
    if (lResp.ok) {
      const logData = await lResp.json();
      operatorLogs = logData.logs || [];
      updateReasoningStream();
    }
  } catch (e) {}
}

function updateHUD() {
  if (!telemetryData) return;

  document.getElementById("connection-status").textContent = "CLUSTER CONNECTED";
  document.getElementById("epoch-counter").textContent = `EPOCH ${telemetryData.epoch || 0}`;
  document.getElementById("val-throughput").innerHTML = `${telemetryData.throughput_records_per_sec || 0.0} <span class="unit">rec/sec</span>`;
  document.getElementById("val-total-records").textContent = telemetryData.total_sensor_records || 0;
  document.getElementById("val-frames").textContent = telemetryData.total_frames_received || 0;

  let activeCount = 0;
  let deadCount = 0;
  nodeData.forEach(n => {
    if (n.is_alive) activeCount++;
    else deadCount++;
  });
  document.getElementById("val-active-pods").textContent = activeCount;
  document.getElementById("val-depleted-pods").textContent = deadCount;

  // Sync sliders if not currently being dragged
  if (clusterParameters.aggregation_epoch && !document.getElementById("slider-epoch").matches(":active")) {
    document.getElementById("slider-epoch").value = clusterParameters.aggregation_epoch;
    document.getElementById("lbl-epoch-val").textContent = `${clusterParameters.aggregation_epoch}s`;
  }
  if (clusterParameters.radius && !document.getElementById("slider-radius").matches(":active")) {
    document.getElementById("slider-radius").value = clusterParameters.radius;
    document.getElementById("lbl-radius-val").textContent = `${clusterParameters.radius}m`;
  }

  // Update Hazard Button states
  document.getElementById("btn-wildfire").classList.toggle("active", !!activeHazards["sector-nw"]);
  document.getElementById("btn-battery").classList.toggle("active", !!activeHazards["sector-sw"]);

  // Sector list
  const secList = document.getElementById("sector-list");
  if (telemetryData.sector_breakdown) {
    secList.innerHTML = "";
    for (const [sec, stat] of Object.entries(telemetryData.sector_breakdown)) {
      const isFire = activeHazards[sec] === "WILDFIRE_THERMAL_SURGE";
      const isBatt = activeHazards[sec] === "BATTERY_CRITICAL_DEPTH";
      const tempDisplay = isFire ? "68.4°C [ALERT]" : `${stat.mean_temp || 25}°C`;
      
      const row = document.createElement("div");
      row.className = "sector-row";
      if (isFire) row.style.borderLeft = "3px solid var(--accent-red)";
      if (isBatt) row.style.borderLeft = "3px solid var(--accent-amber)";
      row.innerHTML = `
        <span class="name">${sec}</span>
        <span class="frames">${stat.frames} frames</span>
        <span class="temp" style="${isFire ? 'color: var(--accent-red); font-weight: bold;' : ''}">${tempDisplay}</span>
      `;
      secList.appendChild(row);
    }
  }

  // Live ingest stream
  const logStream = document.getElementById("log-stream");
  if (telemetryData.recent_frames && telemetryData.recent_frames.length > 0) {
    logStream.innerHTML = "";
    telemetryData.recent_frames.slice(-5).reverse().forEach(f => {
      const line = document.createElement("div");
      line.className = "log-line";
      line.innerHTML = `<strong>[${f.source_sector}]</strong> ${f.frame_id}: ${f.aggregated_nodes?.length || 1} records | ${f.mean_temperature_c}°C`;
      logStream.appendChild(line);
    });
  }
}

function updateReasoningStream() {
  const rStream = document.getElementById("reasoning-stream");
  if (!rStream || operatorLogs.length === 0) return;
  rStream.innerHTML = "";
  operatorLogs.slice(-4).reverse().forEach(log => {
    const entry = document.createElement("div");
    entry.className = "reasoning-entry";
    entry.innerHTML = `
      <span class="r-time">${log.time}</span>
      <span class="r-action">[${log.action}]</span>
      <span class="r-msg">${log.reasoning}</span>
    `;
    rStream.appendChild(entry);
  });
}

function spawnConvergecastParticles() {
  const sinkPx = scaleCoord(SINK_X);
  const sinkPy = scaleCoord(SINK_Y);

  nodeData.forEach(n => {
    if (!n.is_alive) return;
    const nx = scaleCoord(n.x);
    const ny = scaleCoord(n.y);
    const isFire = activeHazards[n.sector] === "WILDFIRE_THERMAL_SURGE";
    
    // Nodes spawn packets randomly
    if (Math.random() < 0.25) {
      particles.push(new PacketParticle(nx, ny, sinkPx, sinkPy, n.sector, isFire));
    }
  });
}

// 60 FPS Render Loop
function animate(timestamp) {
  animationTime = timestamp;
  ctx.clearRect(0, 0, canvas.width, canvas.height);

  // 1. Draw Grid Lines
  ctx.strokeStyle = "#141c2c";
  ctx.lineWidth = 1;
  const step = canvas.width / 10;
  for (let i = 0; i <= canvas.width; i += step) {
    ctx.beginPath();
    ctx.moveTo(i, 0);
    ctx.lineTo(i, canvas.height);
    ctx.stroke();

    ctx.beginPath();
    ctx.moveTo(0, i);
    ctx.lineTo(canvas.width, i);
    ctx.stroke();
  }

  // Crosshairs for Sectors
  ctx.strokeStyle = "#1e314f";
  ctx.lineWidth = 1.5;
  ctx.setLineDash([6, 6]);
  ctx.beginPath();
  ctx.moveTo(canvas.width / 2, 0);
  ctx.lineTo(canvas.width / 2, canvas.height);
  ctx.moveTo(0, canvas.height / 2);
  ctx.lineTo(canvas.width, canvas.height / 2);
  ctx.stroke();
  ctx.setLineDash([]);

  // Active Hazard Ambient Glow Overlay
  if (activeHazards["sector-nw"]) {
    const pulse = 0.15 + 0.08 * Math.sin(timestamp * 0.005);
    const fireGrad = ctx.createRadialGradient(scaleCoord(25), scaleCoord(25), 10, scaleCoord(25), scaleCoord(25), scaleCoord(35));
    fireGrad.addColorStop(0, `rgba(255, 23, 68, ${pulse * 1.5})`);
    fireGrad.addColorStop(1, "rgba(255, 23, 68, 0)");
    ctx.fillStyle = fireGrad;
    ctx.fillRect(0, 0, canvas.width / 2, canvas.height / 2);
  }

  if (activeHazards["sector-sw"]) {
    const pulse = 0.12 + 0.05 * Math.sin(timestamp * 0.004);
    const battGrad = ctx.createRadialGradient(scaleCoord(25), scaleCoord(75), 10, scaleCoord(25), scaleCoord(75), scaleCoord(35));
    battGrad.addColorStop(0, `rgba(255, 171, 0, ${pulse})`);
    battGrad.addColorStop(1, "rgba(255, 171, 0, 0)");
    ctx.fillStyle = battGrad;
    ctx.fillRect(0, canvas.height / 2, canvas.width / 2, canvas.height / 2);
  }

  // Sector Labels
  ctx.fillStyle = "#334e7a";
  ctx.font = "12px JetBrains Mono";
  ctx.fillText("NAMESPACE: sector-nw", 15, 25);
  ctx.fillText("NAMESPACE: sector-ne", canvas.width / 2 + 15, 25);
  ctx.fillText("NAMESPACE: sector-sw", 15, canvas.height / 2 + 25);
  ctx.fillText("NAMESPACE: sector-se", canvas.width / 2 + 15, canvas.height / 2 + 25);

  const sinkPx = scaleCoord(SINK_X);
  const sinkPy = scaleCoord(SINK_Y);

  // 2. Convergecast Static Links
  nodeData.forEach(n => {
    if (!n.is_alive) return;
    const nx = scaleCoord(n.x);
    const ny = scaleCoord(n.y);

    const isHazard = activeHazards[n.sector] === "WILDFIRE_THERMAL_SURGE";
    ctx.strokeStyle = isHazard ? "rgba(255, 68, 68, 0.35)" : "rgba(0, 229, 255, 0.2)";
    ctx.lineWidth = isHazard ? 2.0 : 1.5;
    ctx.beginPath();
    ctx.moveTo(nx, ny);
    ctx.lineTo(sinkPx, sinkPy);
    ctx.stroke();
  });

  // 3. Update & Draw Packet Particles
  if (timestamp - lastSpawnTime > 800) {
    spawnConvergecastParticles();
    lastSpawnTime = timestamp;
  }

  particles = particles.filter(p => {
    const alive = p.update();
    if (!alive) {
      // Reached sink: trigger sink pulse
      sinkWaves.push(new SinkWave(sinkPx, sinkPy));
    } else {
      p.draw(ctx);
    }
    return alive;
  });

  // 4. Update & Draw Sink Pulse Waves
  sinkWaves = sinkWaves.filter(w => {
    const alive = w.update();
    if (alive) w.draw(ctx);
    return alive;
  });

  // 5. Draw Sensor Pods with Breathing Glow Rings
  nodeData.forEach(n => {
    const nx = scaleCoord(n.x);
    const ny = scaleCoord(n.y);
    const isFire = activeHazards[n.sector] === "WILDFIRE_THERMAL_SURGE";
    const isBatt = activeHazards[n.sector] === "BATTERY_CRITICAL_DEPTH";

    // Pulsing halo for active nodes
    if (n.is_alive) {
      const haloPulse = 8 + 3 * Math.sin(timestamp * 0.006 + n.x);
      ctx.beginPath();
      ctx.arc(nx, ny, haloPulse, 0, Math.PI * 2);
      if (isFire) {
        ctx.fillStyle = "rgba(255, 23, 68, 0.25)";
      } else if (isBatt) {
        ctx.fillStyle = "rgba(255, 171, 0, 0.25)";
      } else if (n.role === "GATEWAY") {
        ctx.fillStyle = "rgba(213, 0, 249, 0.2)";
      } else {
        ctx.fillStyle = "rgba(0, 230, 118, 0.15)";
      }
      ctx.fill();
    }

    // Node core
    ctx.beginPath();
    ctx.arc(nx, ny, n.is_alive ? 6 : 4, 0, Math.PI * 2);
    if (!n.is_alive) {
      ctx.fillStyle = "#555555";
    } else if (isFire) {
      ctx.fillStyle = "#ff1744";
    } else if (isBatt) {
      ctx.fillStyle = "#ffab00";
    } else if (n.role === "GATEWAY") {
      ctx.fillStyle = "#d500f9";
    } else {
      ctx.fillStyle = "#00e676";
    }
    ctx.fill();

    // Node Tag
    ctx.fillStyle = "#cbd5e1";
    ctx.font = "10px JetBrains Mono";
    ctx.fillText(n.node_id.replace("sensor-", ""), nx + 9, ny + 3);
  });

  // 6. Draw Central Root Sink with Rotating Radar Ping
  const sinkBreathing = 16 + 4 * Math.sin(timestamp * 0.004);
  ctx.beginPath();
  ctx.arc(sinkPx, sinkPy, sinkBreathing, 0, Math.PI * 2);
  ctx.fillStyle = "rgba(0, 229, 255, 0.12)";
  ctx.fill();

  ctx.beginPath();
  ctx.arc(sinkPx, sinkPy, 9, 0, Math.PI * 2);
  ctx.fillStyle = "#00e5ff";
  ctx.shadowColor = "#00e5ff";
  ctx.shadowBlur = 15;
  ctx.fill();
  ctx.shadowBlur = 0;

  ctx.fillStyle = "#ffffff";
  ctx.font = "bold 11px JetBrains Mono";
  ctx.fillText("ROOT SINK (CORE)", sinkPx - 46, sinkPy - 18);

  requestAnimationFrame(animate);
}

// Scenario and Control Deck Event Listeners
function setupControls() {
  document.getElementById("btn-wildfire").addEventListener("click", async () => {
    await fetch("/api/control/scenario", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ scenario: "wildfire_nw" })
    });
    fetchTelemetry();
  });

  document.getElementById("btn-battery").addEventListener("click", async () => {
    await fetch("/api/control/scenario", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ scenario: "battery_sw" })
    });
    fetchTelemetry();
  });

  document.getElementById("btn-reset").addEventListener("click", async () => {
    await fetch("/api/control/scenario", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ scenario: "reset" })
    });
    fetchTelemetry();
  });

  const sliderEpoch = document.getElementById("slider-epoch");
  sliderEpoch.addEventListener("input", (e) => {
    document.getElementById("lbl-epoch-val").textContent = `${e.target.value}s`;
  });
  sliderEpoch.addEventListener("change", async (e) => {
    await fetch("/api/control/scenario", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        scenario: "set_parameters",
        parameters: { aggregation_epoch: parseFloat(e.target.value) }
      })
    });
    fetchTelemetry();
  });

  const sliderRadius = document.getElementById("slider-radius");
  sliderRadius.addEventListener("input", (e) => {
    document.getElementById("lbl-radius-val").textContent = `${e.target.value}m`;
  });
  sliderRadius.addEventListener("change", async (e) => {
    await fetch("/api/control/scenario", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        scenario: "set_parameters",
        parameters: { radius: parseFloat(e.target.value) }
      })
    });
    fetchTelemetry();
  });
}

// Initialize
setupControls();
setInterval(fetchTelemetry, 1500);
fetchTelemetry();
requestAnimationFrame(animate);
