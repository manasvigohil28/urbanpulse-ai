"""
UrbanPulse AI — Prediction Summary Generator
============================================
Aggregates intersection predictions into an executive city-wide summary.
"""
from typing import List
from shared.schemas.prediction import PredictedIntersectionSnapshot, CityPredictionSummary, RiskLevel

class PredictionSummaryGenerator:
    def generate(self, intersections: List[PredictedIntersectionSnapshot]) -> CityPredictionSummary:
        if not intersections:
            return CityPredictionSummary(
                highest_risk_intersection="None",
                lowest_speed_intersection="None",
                most_congested_intersection="None",
                city_risk=RiskLevel.LOW,
                predicted_city_delay_min=0.0,
                predicted_city_emission_index=0.0,
                outlook_text="No active predictions."
            )

        # Analyze 15-min predictions
        highest_risk_val = -1
        highest_risk_name = "None"
        
        lowest_speed = 999.9
        lowest_speed_name = "None"
        
        max_density = -1
        max_density_name = "None"
        
        risk_map = {RiskLevel.LOW: 1, RiskLevel.MEDIUM: 2, RiskLevel.HIGH: 3, RiskLevel.CRITICAL: 4}
        total_risk = 0
        total_delay = 0.0

        for snap in intersections:
            pred15 = snap.prediction.prediction_15min
            rval = risk_map[pred15.risk_level]
            total_risk += rval
            
            if rval > highest_risk_val:
                highest_risk_val = rval
                highest_risk_name = snap.name
                
            if pred15.future_speed_kmh < lowest_speed:
                lowest_speed = pred15.future_speed_kmh
                lowest_speed_name = snap.name
                
            if pred15.future_density_percent > max_density:
                max_density = pred15.future_density_percent
                max_density_name = snap.name
                
            # Naive delay approximation based on travel time diff vs ideal
            # Ideal assumed to be ~15s (200m @ ~48km/h)
            delay_s = max(0.0, pred15.travel_time_s - 15.0)
            total_delay += delay_s

        avg_risk = total_risk / len(intersections)
        city_risk = RiskLevel.LOW
        if avg_risk >= 3.5: city_risk = RiskLevel.CRITICAL
        elif avg_risk >= 2.5: city_risk = RiskLevel.HIGH
        elif avg_risk >= 1.5: city_risk = RiskLevel.MEDIUM
        
        # Simple heuristic for emission index based on delay and density
        emission_index = min(100.0, (avg_risk * 20.0) + (total_delay / 60.0 * 2))
        
        congested_count = sum(1 for s in intersections if risk_map[s.prediction.prediction_15min.risk_level] >= 3)
        
        outlook = (
            f"Today's Outlook: {congested_count} intersection(s) likely to become highly congested. "
            f"Average city speed expected to drop in some zones. "
            f"Highest Risk: {highest_risk_name}. "
            f"Expected peak congestion requires mitigation."
        )

        return CityPredictionSummary(
            highest_risk_intersection=highest_risk_name,
            lowest_speed_intersection=lowest_speed_name,
            most_congested_intersection=max_density_name,
            city_risk=city_risk,
            predicted_city_delay_min=round(total_delay / 60.0, 1),
            predicted_city_emission_index=round(emission_index, 1),
            outlook_text=outlook
        )
