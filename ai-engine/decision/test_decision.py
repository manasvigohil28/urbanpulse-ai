"""
UrbanPulse AI — Decision Engine Synthetic Tester
================================================
CLI script to verify the Decision Engine (Phase 6).
Mocks an OptimizedCitySignals input containing an emergency vehicle.
"""
import sys
import json
from pathlib import Path
import time

# Ensure ai-engine root is on PYTHONPATH
sys.path.insert(0, str(Path(__file__).parent.parent))

from shared.schemas.optimization import (
    OptimizedCitySignals, OptimizedIntersection, SignalPlan, 
    CoordinationPlan, ImpactEstimate, OptimizationSummary
)
from decision.decision_engine import DecisionEngine

def run_test():
    print("Initializing DecisionEngine...")
    engine = DecisionEngine()
    
    # Mock Phase 5 Output
    sp_cur = SignalPlan(40, 40, 40, 40)
    sp_opt = SignalPlan(65, 65, 20, 20)
    co = CoordinationPlan(True, "Iskcon Crossroad", 45.0, 15)
    imp = ImpactEstimate(28.0, 31.0, 14.0, 18.0, 11.0)
    
    o_int = OptimizedIntersection(
        intersection="SG Highway Junction",
        traffic_pressure=95.0,
        priority="CRITICAL",
        current_signal_plan=sp_cur,
        optimized_signal_plan=sp_opt,
        coordination=co,
        expected_impact=imp,
        reasoning=["Predicted LOS F within 10 minutes", "Ambulance detected on Northbound approach"]
    )
    
    summary = OptimizationSummary(1, "SG Highway Junction", 28.0, 18.0, True)
    signals = OptimizedCitySignals(timestamp="now", summary=summary, intersections=[o_int])

    t0 = time.perf_counter()
    mission = engine.process(signals)
    t1 = time.perf_counter()

    print("\n=============================================")
    print("CITY MISSION READY")
    print("=============================================\n")
    
    print(f"Mission ID: {mission.metadata.mission_id}")
    print(f"Type: {mission.metadata.mission_type.value}")
    print(f"Status: {mission.metadata.status.value}")
    print(f"Priority: {mission.metadata.priority_score}/100 ({mission.metadata.priority_level})")
    print(f"Human Approval Required: {mission.approval_required}")
    
    if mission.emergency_corridor.active:
        print(f"\n[EMERGENCY CORRIDOR ACTIVATED]")
        print(f"Vehicle: {mission.emergency_corridor.vehicle_type}")
        print(f"Route: {' -> '.join(mission.emergency_corridor.route)}")
        print(f"Est. Time Saved: {mission.emergency_corridor.estimated_time_saved_s}s")
        
    print("\n" + mission.mission_brief)
    
    print("--- Execution Plan ---")
    for step in mission.execution_plan:
        print(f"Step {step.step_number}: {step.action}")
        
    print(f"\n--- Rollback Plan ---")
    print(f"IF: {mission.rollback_plan.trigger_condition}")
    print(f"THEN: {mission.rollback_plan.revert_action}")
    
    print("\n--- Multi-Agent Consensus ---")
    print(mission.multi_agent_summary.consensus)
    print(mission.multi_agent_summary.emergency_agent_perspective)
    
    print("\n--- Timeline ---")
    for event in mission.timeline:
        print(f"{event.timestamp} | {event.event_name}")
        
    print(f"\nExecution Time: {(t1 - t0) * 1000.0:.2f} ms")


if __name__ == "__main__":
    run_test()
