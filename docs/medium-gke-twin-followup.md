# Medium Story: Copy-Paste Ready Edition (Part 2 — The GKE Distributed Twin)

> **Instructions for Medium:**
> 1. Go to [Medium.com/new-story](https://medium.com/new-story)
> 2. Copy the **Title** and **Subtitle** below into the Medium header.
> 3. Copy-paste the body text below directly into the Medium editor.
> 4. Where you see **`[DRAG & DROP IMAGE/VIDEO: ...]`**, simply drag the corresponding file from your local `docs/images/` or `docs/videos/` folder directly into the Medium post.
> 5. Set the 5 recommended tags before clicking **Publish**.

---

### Title:
From a 2012 NetLogo Thesis to Google Cloud GKE Autopilot: Running an Agentic Cyber-Physical Sensor Twin in Kubernetes

### Subtitle:
What happens when you turn a 14-year-old wireless sensor network thesis into containerized microservices across isolated namespaces, governed by an autonomous Gemini AI operator.

---

### Recommended Medium Tags:
- `Kubernetes`
- `Google Cloud`
- `Artificial Intelligence`
- `Distributed Systems`
- `Software Architecture`

---

### Body Content:

In my previous post—*[From NetLogo in 2012 to an AI Agent Swarm in 2026: What 14 Years Taught Me About Wireless Sensors, Battery Burnout, and LLM Token Economics](https://medium.com/@your-handle/from-netlogo-in-2012-to-an-ai-agent-swarm-in-2026)*—I walked through what happened when I dusted off my 14-year-old Master's thesis from Carleton University, converted its mathematical convergecast algorithms into modern physics engines, and paired them with Google AntiGravity and Gemini models.

At the end of that article, I genuinely thought I had closed the book. I had answered the open questions from my 2012 *Future Work* section, extracted my architectural lessons on why LLMs shouldn't be used where edge math belongs, and went back to tinkering with ESP32 microcontrollers on my workbench.

Case closed. Loop completed. Back to real life.

...Well, *(or at least, that’s what I told myself)*.

Because as anyone who builds distributed systems knows, there is an itch you can never quite scratch once an algorithm starts running in your head. 

I kept asking myself: *Simulations on a browser canvas are fine and comfortable. But what happens if I push this algorithm out of the sandbox and drop it into the messy, unforgiving reality of a modern cloud-native substrate? What happens when this cyber-physical sensor network is deployed as real microservices across a distributed Kubernetes cluster—specifically, Google Kubernetes Engine (GKE) Autopilot?*

---

### The Biological Blueprint: From Forest Mycelium to Cellular Membranes

In my first article, I anchored the LCAC convergecast algorithm in the natural architecture of an old-growth forest: how thousands of miles of subterranean fungal mycelium pass nutrients and distress signals between elder trees without burning out a single root.

Most of all human invention is modeled out of natural concepts or natural systems *(or at least, the ones resilient enough to survive)*.

And when you move from an open forest floor into the dense architecture of Kubernetes, biology offers an even more ruthless lesson about distributed scale: **compartmentalization**.

In a living biological cell, life doesn’t slosh around in a single undifferentiated puddle of protoplasm. Organelles are strictly partitioned behind selective lipid membranes:
- **Mitochondria** generate metabolic energy inside their own double-membrane silos.
- **Lysosomes** isolate caustic digestive enzymes so they don't dissolve the surrounding cytoplasm.
- The **Nucleus** shields the master genetic blueprint behind a fortified double envelope.

Yet, through biochemical ion channels and molecular motor proteins, these isolated compartments communicate continuously to maintain systemic homeostasis. If one zone experiences localized oxidative stress or a thermal spike, the cell doesn't panic and self-destruct; it dynamically reroutes energy, throttles metabolic burn in the affected region, and protects the core at all costs.

Looking at Kubernetes, the parallel was staring right back at me:
- What if geographic sensor tiles weren't just theoretical Cartesian squares on a whiteboard, but **isolated Kubernetes namespaces**?
- What if individual sensor motes were **containerized microservice pods** running localized physical radio transceivers?
- What if the convergecast tree was a living directed acyclic graph (DAG) of multi-hop network calls terminating at a dedicated **Root Sink LoadBalancer**?
- And what if the human network operator—the engineer monitoring telemetry dials and tweaking aggregation intervals—was replaced by an **Autonomous Gemini Agent** watching the cluster pulse and rebalancing the swarm in real time?

Here is what happened when I brought a 14-year-old thesis into the modern cloud-native era and deployed it live on Google Cloud.

---

### The Evolution: 14 Years in Three Stages

Before touching Kubernetes YAML, it’s worth stepping back to see how distributed computing has shifted over the past decade and a half:

[DRAG & DROP IMAGE: docs/images/architecture-evolution-14-years.jpg]  
*Caption: The 14-Year Evolution: From 2012 NetLogo turtles on an AMD desktop to 2026 Agentic Swarms with Google AntiGravity, and finally to a distributed cyber-physical twin running on Google Cloud GKE Autopilot.*

In 2012, running 800 simulated sensor motes on a quad-core desktop required every ounce of CPU optimization. In 2026, managed cloud control planes like **GKE Autopilot** dynamically provision compute, adjust pod bin-packing, and enforce operational policies without requiring me to manage a single virtual machine.

---

### The Construct: Architecting the Distributed Cyber-Physical Twin

To turn the 2012 LCAC algorithm into a true cloud-native architecture, I broke the system into three distinct decoupled tiers deployed across private GKE Autopilot infrastructure:

```
+-----------------------------------------------------------------------------------+
|                            GKE AUTOPILOT CLUSTER                                  |
|                                                                                   |
|  [Namespace: sector-nw]      [Namespace: sector-ne]                               |
|   +-------------------+       +-------------------+                               |
|   | 5x Sensor Pods    |       | 5x Sensor Pods    |                               |
|   | (Temp, Battery)   |       | (Temp, Battery)   |                               |
|   +---------+---------+       +---------+---------+                               |
|             |                           |                                         |
|             +------------+ +------------+                                         |
|                          | |                                                      |
|                          v v                                                      |
|                 [Namespace: wsn-core]                                             |
|             +----------------------------+                                        |
|             |  Spatial RF Broker         |                                        |
|             |  - 2D Coordinate Matrix    |                                        |
|             |  - Path Loss & SINR Noise  |                                        |
|             |  - Carrier Sense Mutex     |                                        |
|             +--------------+-------------+                                        |
|                            |                                                      |
|                            v                                                      |
|             +----------------------------+       +------------------------------+ |
|             |  Root Base Station (Sink)  |<======| Autonomic Gemini Operator    | |
|             |  - Convergecast Ingest     |       | - 60 FPS Particle HUD        | |
|             |  - Multi-hop Aggregation   |       | - Hazard Stress Dials        | |
|             |  - Real-time Telemetry API |       | - Live Agent Reasoning Stream| |
|             +--------------+-------------+       +------------------------------+ |
|                            |                                                      |
+----------------------------+------------------------------------------------------+
                             |
                             v Exposed via Cloud LoadBalancer
              [ Public External Endpoint: http://{IP-address} ]
```

#### 1. Quadrant Namespaces & Sensor Pods
The sensor field is partitioned into four quadrant namespaces: `sector-nw`, `sector-ne`, `sector-sw`, and `sector-se`. Each namespace runs a deployment of sensor pods representing physical motes.
- Each sensor container maintains its own local state: Cartesian coordinates `(x, y)`, transmission radius `r`, battery energy level `E_res` (joules), and local environmental sensors (ambient temperature, humidity).
- Sensors execute the **DDS (Dynamic Dominating Set)** protocol: discovering neighbors within range, rotating relay leadership, and aggregating data from leaf nodes before transmitting upstream.

#### 2. The Spatial RF Broker (`wsn-core` namespace)
In a real wireless sensor network, electromagnetic waves propagate through air; in Kubernetes, pods communicate over software-defined overlays. To emulate physical wireless dynamics without faking data:
- The **Spatial RF Broker** acts as the simulated physical layer.
- When a pod transmits, it queries the broker to verify which neighbors are within physical radio range `r`.
- The broker calculates signal attenuation, models carrier-sense contention (LCAC's dual-semaphore mutex), and tracks packet collision states.

#### 3. The Root Base Station & Autonomic Cockpit
The Root Sink pod sits at the center of the coordinate space `(50, 50)`.
- It ingests convergecast frames via an internal REST API, aggregates records, verifies packet integrity, and calculates real-time **Packet Delivery Ratio (PDR)**.
- It serves the **Cyber-Physical Observation Cockpit**—a high-fidelity 60 FPS HTML5 canvas displaying real-time packet particle flows, expanding radar pulse rings, and interactive operator dials.

---

### Video Demonstration: The Twin in Action

Now that the architecture and mapping of LCAC onto Kubernetes microservices are clear, seeing it live under high-frequency convergecast makes the system's dynamic behavior immediately apparent.

I recorded a continuous 1080p walkthrough of the live cluster running on Google Cloud, complete with real-time convergecast packet particle flows, interactive scenario stress injections, and live Autonomic Gemini reasoning feeds:

[DRAG & DROP VIDEO: docs/videos/lcac-gke-twin-demo.mp4]  
*Caption: Full 1080p Walkthrough: Watch the 20-pod GKE Autopilot sensor swarm stream convergecast packets to the Root Sink, endure an injected wildfire anomaly, and dynamically rebalance under Gemini Autonomic governance.*

*(If you are reading on mobile or prefer a quick glance, here is the live preview of Act III—the Wildfire anomaly injection and Gemini’s instantaneous epoch contraction):*

[DRAG & DROP IMAGE: docs/images/gke-twin-demo-preview.gif]  
*Caption: Act III Excerpt: Sector-NW thermal surge triggers ambient heatwave, emergency 68.4°C alert, and autonomous epoch contraction.*

---

### The Live Simulation: Stress Testing & Autonomic Adaptation

With the cluster operational, I exposed the Root Sink via a Google Cloud Load Balancer external IP and initiated live convergecast ingestion.

[DRAG & DROP IMAGE: docs/images/gke-twin-cockpit-animated-nominal.png]  
*Caption: Nominal Swarm Operation: 20 active pods across 4 namespaces streaming cyan packet particles into the central Root Sink at 100% PDR with zero RF collisions.*

#### Baseline Nominal State:
- **Active Pods**: 20/20 healthy across all 4 sectors.
- **Packet Delivery Ratio**: **100.0%** across 2,700+ aggregated records.
- **Throughput**: ~12.4 sensor records/second.
- **RF Collisions**: 0 (LCAC semaphore arbitration successfully eliminated overlapping transmissions).

#### Scenario 1: Wildfire Thermal Anomaly in Sector-NW
To test real-time resilience, I used the control deck to inject an environmental crisis: an ambient temperature spike to 68.4°C across `sector-nw`, simulating an encroaching wildfire perimeter.

[DRAG & DROP IMAGE: docs/images/gke-twin-cockpit-wildfire-autonomic.png]  
*Caption: Act III Anomaly Injection: Sector-NW erupts in an ambient red thermal heatwave as the Autonomic Gemini Agent dynamically contracts the aggregation epoch to 1.2s to accelerate fire perimeter egress.*

The response was immediate and multi-tiered:
1. **Telemetry Alert**: Sector-NW telemetry turned red, flagging an emergency thermal gradient.
2. **Autonomic Agent Intervention**: The Gemini Autonomic Agent detected the temperature anomaly in the telemetry stream and instantly contracted the cluster aggregation epoch from **3.0s down to 1.2s**:
   ```text
   15:32:26 [HAZARD_INJECTION_WILDFIRE] Gemini Autonomic Agent: 
   Ambient temp in sector-nw spiked to 68°C. Contracted aggregation epoch 
   to 1.2s to prioritize real-time fire perimeter egress.
   ```
3. **PDR Integrity**: Even with the accelerated transmission frequency, the LCAC semaphore protocol dynamically throttled leaf node handshakes, maintaining **100% PDR** with zero lost alert frames.

#### Scenario 2: Battery Depth Critical in Sector-SW
Next, I simulated energy exhaustion in Sector-SW, forcing node residual batteries below 22%:
- Sector-SW nodes entered power-conserving sleep cycles.
- The Gemini Agent reconfigured topology routing vectors, diverting multi-hop packets through the neighboring Sector-SE gateway bridge to protect Sector-SW nodes from complete battery death.

#### Scenario 3: Restoring Swarm Equilibrium
Clicking `🔄 RESTORE NOMINAL` returned the cluster to baseline:

[DRAG & DROP IMAGE: docs/images/gke-twin-cockpit-restored.png]  
*Caption: Swarm Equilibrium Restored: Balanced 4-cluster convergecast DAG operating at 3.0s epoch.*

```text
15:32:34 [EQUILIBRIUM_RESTORED] Gemini Autonomic Agent: 
Swarm nominal. Balanced 4-cluster convergecast DAG active at 3.0s epoch.
```

---

### What 14 Years Taught Me: The Pragmatic Pulse Check

Revisiting a Master's thesis after 14 years is a humbling experience. It forces you to ask: *What stood the test of time, and what was completely replaced?*

1. **The Math Still Holds**:  
   The core thesis intuition from 2012—that rotating cluster leadership (DDS) and using localized dual-semaphore handshakes (LCAC) prevents both battery burnout and packet collisions—worked just as flawlessly across containerized Kubernetes pods in 2026 as it did across NetLogo turtles in 2012. Fundamentals don't expire.
2. **Kubernetes as a Physics Simulator**:  
   Treating Kubernetes namespaces as physical geographical regions and pods as autonomous edge sensors isn't just a clever hack; it mirrors modern edge-computing realities. In smart cities, oil fields, and wildfire defense networks, edge nodes run containerized runtimes (K3s, MicroK8s) that must organize autonomously under harsh bandwidth constraints.
3. **The Role of the AI Agent is Governance, Not Micro-Management**:  
   One of my biggest takeaways from building Sim-C and the GKE Twin: **Do not use LLMs to route individual packets.** Having an AI model decide every hop burns massive tokens and introduces hundreds of milliseconds of latency. The winning architecture is hierarchical: let fast, deterministic mathematical algorithms (LCAC) handle sub-millisecond packet routing on the ground, while the LLM agent (Gemini) sits at the governance layer—observing macro telemetry, detecting anomalies, and tuning control dials over multi-second epochs.

---

### Code, Artifacts & Next Steps

All Kubernetes manifests, container Dockerfiles, the Spatial RF Broker, and the Cyber-Physical Observation Cockpit are open source and available in the repository:

👉 **[GitHub: agentic-lcac-trilogy](https://github.com/mhub613/agentic-lcac-trilogy)**

Whether you are working on edge IoT, wireless sensor networks, or multi-agent autonomous swarms, I invite you to clone the repo, spin up the twin, and explore the code.

As for me? This time, the loop really does feel complete. From whiteboard mathematical proofs in Ottawa in 2012, to NetLogo grid worlds, to wildfire physics and multi-agent AI swarms, and finally to real containerized pods running across Google Cloud GKE Autopilot.

*(Or at least, until I get the irresistible urge to mount these ESP32 microcontrollers onto actual hexacopter drones).*

Until then, happy building.
