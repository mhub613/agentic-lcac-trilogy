"""
Core Data Models for GKE Distributed Cyber-Physical Twin (LCAC-K8s)
"""
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Optional
import time

@dataclass
class NodeCoordinate:
    x: float
    y: float
    z: float = 0.0

@dataclass
class NodeRegistration:
    node_id: str
    namespace: str
    ip: str
    port: int
    x: float
    y: float
    radius_meters: float
    initial_energy_joules: float
    registered_at: float = field(default_factory=time.time)

@dataclass
class NeighborInfo:
    node_id: str
    namespace: str
    ip: str
    port: int
    distance_meters: float
    rssi_dbm: float

@dataclass
class SensorTelemetry:
    node_id: str
    namespace: str
    epoch: int
    temperature_c: float
    humidity_percent: float
    residual_energy_joules: float
    energy_percent: float
    is_alive: bool
    role: str  # "LEAF", "CLUSTER_HEAD", "GATEWAY"
    parent_id: Optional[str]
    hop_to_sink: int
    packets_transmitted: int
    packets_received: int
    collisions_encountered: int

@dataclass
class ConvergecastFrame:
    frame_id: str
    epoch: int
    source_node_id: str
    source_sector: str
    aggregated_nodes: List[str]
    mean_temperature_c: float
    max_thermal_gradient: float
    hop_count: int
    residual_energy_joules: float
    timestamp: float = field(default_factory=time.time)

@dataclass
class SectorPolicy:
    sector_name: str
    transmission_radius: float = 35.0
    min_delta_energy_reserve: float = 0.20
    aggregation_epoch_seconds: float = 4.0
    duty_cycle_sleep_seconds: float = 1.0
    hazard_mode: str = "NORMAL"  # "NORMAL", "THERMAL_WARNING", "CRITICAL_WILDFIRE"
