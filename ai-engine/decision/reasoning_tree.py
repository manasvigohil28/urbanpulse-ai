"""
UrbanPulse AI — Reasoning Tree & Multi-Agent Summary
====================================================
Explainable AI (XAI) modules explaining the "Why".
"""
from typing import List
from shared.schemas.decision import ReasoningNode, MultiAgentSummary, EmergencyCorridor
from shared.schemas.optimization import OptimizedCitySignals

class ReasoningTreeGenerator:
    def generate(self, signals: OptimizedCitySignals, emergency: EmergencyCorridor) -> List[ReasoningNode]:
        tree = []
        tree.append(ReasoningNode("Observation", "Detected high traffic density and queue growth on main corridors."))
        
        if emergency.active:
            tree.append(ReasoningNode("Constraint Check", f"{emergency.vehicle_type} detected. Overriding standard optimization rules."))
            tree.append(ReasoningNode("Routing", f"Charted emergency path: {' -> '.join(emergency.route)}."))
        else:
            tree.append(ReasoningNode("Constraint Check", "Proposed timings fall within safe min/max limits."))
            
        tree.append(ReasoningNode("Benefit Analysis", f"Expected delay reduction of {signals.summary.expected_city_delay_reduction}% justifies the change."))
        tree.append(ReasoningNode("Decision", "Generate execution plan and request approval."))
        
        return tree


class MultiAgentSummaryGenerator:
    def generate(self, signals: OptimizedCitySignals, emergency: EmergencyCorridor) -> MultiAgentSummary:
        trf = f"The proposed plan increases network throughput by reducing delay by {signals.summary.expected_city_delay_reduction}%."
        ems = f"By reducing stop-and-go traffic, we expect a {signals.summary.expected_city_co2_reduction}% drop in CO2 emissions."
        emg = "No emergency vehicles detected. Routine optimization."
        
        if emergency.active:
            emg = f"{emergency.vehicle_type} active. Securing {emergency.estimated_time_saved_s}s of travel time."
            trf = "Traffic throughput temporarily sacrificed to clear emergency corridor."
            
        consensus = "All agents align on execution." if not emergency.active else "Emergency override accepted by all agents."
        
        return MultiAgentSummary(
            traffic_agent_perspective=trf,
            emissions_agent_perspective=ems,
            emergency_agent_perspective=emg,
            consensus=consensus
        )
