"""
First-Order Radio Energy Model for WSN Nodes (Heinzelman Radio Model)
Computes real-time Joule expenditure for TX, RX, and idle listening states.
"""
import math

class RadioEnergyEngine:
    def __init__(self, initial_joules: float = 10.0):
        self.initial_joules = max(0.1, initial_joules)
        self.residual_joules = self.initial_joules
        
        # Physical constants (Heinzelman First-Order Model)
        self.E_elec = 50e-9       # 50 nJ/bit for TX/RX electronics
        self.epsilon_amp = 100e-12 # 100 pJ/bit/m^2 for transmit amplifier
        self.E_idle_per_sec = 20e-6 # 20 uJ/sec in idle listening state
        self.E_sleep_per_sec = 1e-9 # 1 nJ/sec deep sleep state

    def consume_tx(self, payload_bits: int, distance_meters: float) -> float:
        """
        E_tx(k, d) = E_elec * k + epsilon_amp * k * d^2
        """
        if self.residual_joules <= 0:
            return 0.0
        
        d = max(1.0, distance_meters)
        cost = (self.E_elec * payload_bits) + (self.epsilon_amp * payload_bits * (d ** 2))
        self.residual_joules = max(0.0, self.residual_joules - cost)
        return cost

    def consume_rx(self, payload_bits: int) -> float:
        """
        E_rx(k) = E_elec * k
        """
        if self.residual_joules <= 0:
            return 0.0
            
        cost = self.E_elec * payload_bits
        self.residual_joules = max(0.0, self.residual_joules - cost)
        return cost

    def consume_idle(self, duration_seconds: float) -> float:
        cost = self.E_idle_per_sec * max(0.0, duration_seconds)
        self.residual_joules = max(0.0, self.residual_joules - cost)
        return cost

    def consume_sleep(self, duration_seconds: float) -> float:
        cost = self.E_sleep_per_sec * max(0.0, duration_seconds)
        self.residual_joules = max(0.0, self.residual_joules - cost)
        return cost

    @property
    def is_alive(self) -> bool:
        return self.residual_joules > 0.0001

    @property
    def percentage(self) -> float:
        return (self.residual_joules / self.initial_joules) * 100.0
