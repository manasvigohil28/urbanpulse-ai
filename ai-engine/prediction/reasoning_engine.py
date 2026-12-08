"""
UrbanPulse AI — Reasoning Engine
================================
XAI feature importance and recommendation generator.
"""
from typing import Dict, List, Tuple
from shared.schemas.prediction import PredictionReasoning, ExpectedImprovement, RiskLevel


class ReasoningEngine:
    def generate_reasoning(self, features: Dict[str, float], growth_rates: Dict[str, float], risk_level: RiskLevel) -> Tuple[PredictionReasoning, List[str], ExpectedImprovement]:
        # Simple XAI feature importance mock based on metrics
        # Normalizing growth rates to form feature importance weights
        total_growth = abs(growth_rates["density"]) + abs(growth_rates["speed"]) + abs(growth_rates["queue"]) + 0.001
        
        feat_imp = {
            "queue_growth": round(abs(growth_rates["queue"]) / total_growth, 2),
            "vehicle_density": round(abs(growth_rates["density"]) / total_growth, 2),
            "speed_drop": round(abs(growth_rates["speed"]) / total_growth, 2),
            "incident": 0.15 if features["incident_count"] > 0 else 0.01,
            "weather": 0.05
        }
        
        # Normalize to sum to ~1.0
        s = sum(feat_imp.values())
        feat_imp = {k: round(v/s, 2) for k, v in feat_imp.items()}
        
        top_factors = [k for k, v in sorted(feat_imp.items(), key=lambda item: item[1], reverse=True)[:2]]
        
        impact = "Traffic will remain stable."
        recs = ["Monitor Intersection"]
        exp_imp = ExpectedImprovement(queue_percent_change=None, delay_percent_change=None, co2_percent_change=None)

        if risk_level in (RiskLevel.HIGH, RiskLevel.CRITICAL):
            impact = "Severe congestion likely if unmitigated."
            recs = ["Increase Green Time", "Suggest Alternate Route"]
            exp_imp = ExpectedImprovement(queue_percent_change=-18.0, delay_percent_change=-24.0, co2_percent_change=-15.0)
        elif risk_level == RiskLevel.MEDIUM:
            impact = "Moderate slowdown expected."
            recs = ["Adjust Signal Cycle"]
            exp_imp = ExpectedImprovement(queue_percent_change=-10.0, delay_percent_change=-12.0, co2_percent_change=-5.0)

        reasoning = PredictionReasoning(
            feature_importance=feat_imp,
            top_factors=top_factors,
            expected_impact=impact
        )
        
        return reasoning, recs, exp_imp
