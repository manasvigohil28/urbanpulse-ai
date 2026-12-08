"""
UrbanPulse AI — Prediction Engine Synthetic Tester
==================================================
CLI script to verify the Prediction Engine isolated from the Vision Engine.
Creates mock ObservationResults, runs them through the pipeline, and prints the result.
"""
import sys
from pathlib import Path
import json

# Ensure ai-engine root is on PYTHONPATH
sys.path.insert(0, str(Path(__file__).parent.parent))

from shared.schemas.observation import ObservationResult, CityState, IntersectionSnapshot, RoadMetadata
from prediction.prediction_engine import PredictionEngine
import datetime
import time

def run_test():
    print("Initializing PredictionEngine...")
    engine = PredictionEngine(history_length=20)
    
    # Create synthetic history to build up growth rates
    intersection = "SG Highway Junction"
    
    meta = RoadMetadata(road_type="arterial", speed_limit_kmh=60, lane_width_m=3.5, traffic_direction="bidirectional", zone_type="commercial", camera_angle=45)
    
    print("Feeding synthetic history (rapidly worsening congestion)...")
    for i in range(5):
        obs = ObservationResult(
            intersection=intersection,
            timestamp=datetime.datetime.now().isoformat(),
            vehicle_count=10 + (i*10),
            cars=8, bikes=1, buses=1, trucks=i,
            average_speed=40.0 - (i*5.0), # Speed dropping
            queue_length=2 + (i*3),       # Queue growing
            lane_density=30.0 + (i*15.0), # Density growing
            los=["B", "C", "D", "E", "F"][i],
            incidents=["Heavy Congestion"] if i > 2 else [],
            confidence=0.9,
            processing_time="2ms"
        )
        cs = CityState(timestamp=obs.timestamp, city_health_score=50.0, total_vehicles=obs.vehicle_count, average_city_speed_kmh=obs.average_speed, critical_intersections=[intersection] if i > 2 else [], intersections=[IntersectionSnapshot(name=intersection, observation=obs, road_metadata=meta)])
        
        # Run prediction
        predicted_cs = engine.process(cs)
        
        # Simulate time passing
        time.sleep(0.1)

    print("\n=============================================")
    print("FINAL PREDICTED CITY STATE (15 Min Horizon)")
    print("=============================================\n")
    
    pred_snap = predicted_cs.intersections[0]
    pred = pred_snap.prediction
    
    print(f"Intersection: {pred.intersection}")
    print(f"Current State: {pred.current_state_summary}")
    print(f"Trend: {pred.prediction_15min.trend.value}")
    print(f"Risk Level (15m): {pred.prediction_15min.risk_level.value}")
    print(f"Predicted Speed (15m): {pred.prediction_15min.future_speed_kmh} km/h")
    print(f"Predicted Queue (15m): {pred.prediction_15min.future_queue_length}")
    print(f"Predicted LOS (15m): {pred.prediction_15min.future_los}")
    print("\n--- XAI Reason ---")
    print(f"Impact: {pred.reasoning.expected_impact}")
    print(f"Top Factors: {pred.reasoning.top_factors}")
    print(f"Feature Importance: {pred.reasoning.feature_importance}")
    print("\n--- Confidence Breakdown ---")
    print(f"Overall: {pred.confidence.overall_score}")
    print(f"Breakdown: {pred.confidence.confidence_breakdown}")
    print("\n--- Actionable Output ---")
    print(f"Recommended Actions: {pred.recommended_actions}")
    print(f"Expected Improvement (if actions taken): {pred.expected_improvement}")
    print(f"\nProcessing Time: {pred.processing_time_ms} ms")
    
    print("\n--- Executive City Summary ---")
    print(f"Highest Risk: {predicted_cs.city_prediction_summary.highest_risk_intersection}")
    print(f"City Risk: {predicted_cs.city_prediction_summary.city_risk}")
    print(f"Outlook: {predicted_cs.city_prediction_summary.outlook_text}")

if __name__ == "__main__":
    run_test()
