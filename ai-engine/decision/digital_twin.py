"""
UrbanPulse AI — Digital Twin State Generator
============================================
Builds the node-state mapping for the Leaflet dashboard.
"""
from typing import List
from shared.schemas.decision import DigitalTwinState, NodeState
from shared.schemas.optimization import OptimizedCitySignals

class DigitalTwinGenerator:
    def generate(self, signals: OptimizedCitySignals) -> DigitalTwinState:
        current = []
        expected = []
        
        for o_int in signals.intersections:
            # Map pressure to colors
            curr_color = "RED" if o_int.traffic_pressure > 80 else ("YELLOW" if o_int.traffic_pressure > 50 else "GREEN")
            current.append(NodeState(o_int.intersection, curr_color, f"Pressure {round(o_int.traffic_pressure)}"))
            
            # Map expected impact to colors
            exp_color = "GREEN" if o_int.expected_impact.delay_reduction_percent > 10 else curr_color
            expected.append(NodeState(o_int.intersection, exp_color, f"Delay -{round(o_int.expected_impact.delay_reduction_percent)}%"))
            
        return DigitalTwinState(current_state=current, expected_state=expected)
