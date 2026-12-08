"""
UrbanPulse AI — Optimization Engine Synthetic Tester
====================================================
CLI script to verify the Optimization Engine.
Creates a mock PredictedCityState and runs it through the optimization pipeline.
"""
import sys
import json
from pathlib import Path
import datetime
import time

# Ensure ai-engine root is on PYTHONPATH
sys.path.insert(0, str(Path(__file__).parent.parent))

from shared.schemas.observation import ObservationResult
from shared.schemas.prediction import (
    PredictedCityState, PredictedIntersectionSnapshot, PredictionResult,
    PredictionWindow, TrafficTrend, RiskLevel, PredictionMetadata, PredictionHorizon,
    PredictionConfidence, PredictionReasoning, ExpectedImprovement, CityPredictionSummary
)
from optimization.optimization_engine import OptimizationEngine

def run_test():
    print("Initializing OptimizationEngine...")
    engine = OptimizationEngine()
    
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    
    # Create Mock Data for SG Highway Junction
    obs1 = ObservationResult(intersection="SG Highway Junction", timestamp=now, vehicle_count=60, cars=40, bikes=5, buses=5, trucks=10, average_speed=12.0, queue_length=15, lane_density=85.0, los="F", incidents=["Heavy Congestion"], confidence=0.9, processing_time="2ms")
    pw1 = PredictionWindow(future_speed_kmh=5.0, future_density_percent=95.0, future_queue_length=25, future_los="F", travel_time_s=120.0, congestion_probability=0.95, severity="CRITICAL", risk_level=RiskLevel.CRITICAL, trend=TrafficTrend.RAPIDLY_WORSENING)
    pr1 = PredictionResult("SG Highway Junction", now, PredictionMetadata(), PredictionHorizon(now,now,now,now,now), "", pw1, pw1, pw1, PredictionConfidence(0.9, {}), PredictionReasoning({},[],""), [], ExpectedImprovement(), 2.0)
    snap1 = PredictedIntersectionSnapshot("SG Highway Junction", obs1, pr1)

    # Create Mock Data for Iskcon Crossroad
    obs2 = ObservationResult(intersection="Iskcon Crossroad", timestamp=now, vehicle_count=50, cars=30, bikes=10, buses=2, trucks=8, average_speed=15.0, queue_length=12, lane_density=75.0, los="E", incidents=[], confidence=0.9, processing_time="2ms")
    pw2 = PredictionWindow(future_speed_kmh=10.0, future_density_percent=85.0, future_queue_length=18, future_los="E", travel_time_s=90.0, congestion_probability=0.85, severity="HIGH", risk_level=RiskLevel.HIGH, trend=TrafficTrend.WORSENING)
    pr2 = PredictionResult("Iskcon Crossroad", now, PredictionMetadata(), PredictionHorizon(now,now,now,now,now), "", pw2, pw2, pw2, PredictionConfidence(0.9, {}), PredictionReasoning({},[],""), [], ExpectedImprovement(), 2.0)
    snap2 = PredictedIntersectionSnapshot("Iskcon Crossroad", obs2, pr2)

    city_summary = CityPredictionSummary("SG Highway Junction", "SG Highway Junction", "SG Highway Junction", RiskLevel.CRITICAL, 25.0, 80.0, "Outlook")
    predicted_cs = PredictedCityState(now, 25.0, 110, 13.5, city_summary, [snap1, snap2])

    t0 = time.perf_counter()
    optimized_signals = engine.process(predicted_cs)
    t1 = time.perf_counter()

    print("\n=============================================")
    print("FINAL OPTIMIZED CITY SIGNALS")
    print("=============================================\n")

    sg_highway = optimized_signals.intersections[0]
    
    print(f"Intersection: {sg_highway.intersection}")
    print(f"Traffic Pressure: {sg_highway.traffic_pressure}/100")
    print(f"Priority: {sg_highway.priority}")
    print("\n--- Signal Plan ---")
    print(f"Current: {sg_highway.current_signal_plan}")
    print(f"Optimized: {sg_highway.optimized_signal_plan}")
    print("\n--- Coordination (Green Wave) ---")
    print(f"Enabled: {sg_highway.coordination.green_wave}")
    print(f"Next Intersection: {sg_highway.coordination.next_intersection}")
    print(f"Recommended Speed: {sg_highway.coordination.recommended_speed_kmh} km/h")
    print("\n--- Expected Impact ---")
    print(f"Delay Reduction: {sg_highway.expected_impact.delay_reduction_percent}%")
    print(f"CO2 Reduction: {sg_highway.expected_impact.co2_reduction_percent}%")
    print("\n--- AI Reasoning ---")
    for r in sg_highway.reasoning:
        print(f"- {r}")

    print("\n=============================================")
    print("AI MISSION BRIEF (Optimization Summary)")
    print("=============================================\n")
    print(f"Signals Optimized: {optimized_signals.summary.signals_optimized}")
    print(f"Highest Priority: {optimized_signals.summary.highest_priority_intersection}")
    print(f"Expected City Delay Reduction: {optimized_signals.summary.expected_city_delay_reduction}%")
    print(f"Expected City CO2 Reduction: {optimized_signals.summary.expected_city_co2_reduction}%")
    print(f"Green Wave Enabled: {optimized_signals.summary.green_wave_enabled}")
    
    print(f"\nExecution Time: {(t1 - t0) * 1000.0:.2f} ms")


if __name__ == "__main__":
    run_test()
