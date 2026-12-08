"""
UrbanPulse AI — Alternative Plans & Risk Assessment
=================================================
Calculates Plan B, Plan C and assesses negative trade-offs.
"""
from typing import List
from shared.schemas.optimization import OptimizedCitySignals, ImpactEstimate
from shared.schemas.decision import AlternativePlan, RiskAssessment

class AlternativePlanGenerator:
    def generate(self, signals: OptimizedCitySignals) -> List[AlternativePlan]:
        # Plan B: Do nothing (baseline)
        plan_b = AlternativePlan(
            plan_name="Plan B: Passive Monitoring",
            description="Maintain current signal timings and monitor queue growth.",
            expected_impact=ImpactEstimate(0.0, 0.0, 0.0, 0.0, 0.0)
        )
        
        # Plan C: Aggressive (Max Green to main artery)
        plan_c = AlternativePlan(
            plan_name="Plan C: Aggressive Flush",
            description="Force maximum green time (90s) to the congested corridor. High disruption to cross-traffic.",
            expected_impact=ImpactEstimate(40.0, 50.0, 5.0, 5.0, 10.0)
        )
        
        return [plan_b, plan_c]


class RiskAssessor:
    def assess(self, signals: OptimizedCitySignals) -> RiskAssessment:
        risks = []
        max_risk = "LOW"
        
        for o_int in signals.intersections:
            diff_e = o_int.optimized_signal_plan.east_green - o_int.current_signal_plan.east_green
            if diff_e < -10:
                risks.append(f"Cross-traffic delay at {o_int.intersection} will increase by ~{abs(diff_e)}s per cycle.")
                max_risk = "MEDIUM"
                
            if o_int.coordination.green_wave:
                risks.append(f"Green Wave to {o_int.coordination.next_intersection} may temporarily trap side-street vehicles.")
                max_risk = "HIGH"
                
        if not risks:
            risks.append("No significant negative impacts anticipated.")
            
        return RiskAssessment(risk_level=max_risk, potential_negative_impacts=risks)
