"""
UrbanPulse AI — Signal Phase Optimizer
======================================
Determines the optimal ratio of green time for North/South vs East/West.
"""
from typing import Tuple

class SignalPhaseOptimizer:
    def optimize_ratios(self, pressure: float) -> Tuple[float, float, float, float]:
        """
        Calculates normalized weight ratios for N, S, E, W.
        Since we don't have individual directional sensors yet, we simulate
        the dominant flow taking the majority of the pressure.
        """
        # In a real setup with directional tracking, we would pass N_pressure, S_pressure etc.
        # For this system, we use heuristics to demonstrate the allocation constraint logic.
        
        # High pressure intersection gets a heavy bias towards main arterial (N/S usually)
        if pressure > 60:
            return (0.35, 0.35, 0.15, 0.15) # 70% to main, 30% to cross
        elif pressure > 30:
            return (0.30, 0.30, 0.20, 0.20) # 60% to main, 40% to cross
        else:
            return (0.25, 0.25, 0.25, 0.25) # Balanced
