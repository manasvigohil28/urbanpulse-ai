"""
UrbanPulse AI — Recommendation Engine & Execution Planner
=======================================================
Translates numerical optimization diffs into human-readable actions and execution plans.
"""
from typing import List
from shared.schemas.decision import ExecutionStep
from shared.schemas.optimization import OptimizedCitySignals

class RecommendationEngine:
    def generate(self, signals: OptimizedCitySignals) -> List[str]:
        recs = []
        for o_int in signals.intersections:
            diff_n = o_int.optimized_signal_plan.north_green - o_int.current_signal_plan.north_green
            if diff_n > 0:
                recs.append(f"Increase North-South Green at {o_int.intersection} by {diff_n}s")
            elif diff_n < 0:
                recs.append(f"Decrease North-South Green at {o_int.intersection} by {abs(diff_n)}s")
                
            if o_int.coordination.green_wave:
                recs.append(f"Activate Green Wave from {o_int.intersection} to {o_int.coordination.next_intersection}")
                
        return recs


class ExecutionPlanner:
    def plan(self, recommendations: List[str]) -> List[ExecutionStep]:
        steps = []
        for i, rec in enumerate(recommendations, 1):
            target = "City-Wide"
            if "at" in rec:
                parts = rec.split("at ")
                if len(parts) > 1:
                    target = parts[1].split(" by")[0]
            
            steps.append(ExecutionStep(
                step_number=i,
                action=rec,
                target_intersection=target,
                dependencies=[i-1] if i > 1 else []
            ))
            
        steps.append(ExecutionStep(
            step_number=len(steps)+1,
            action="Monitor intersections for 5 minutes",
            target_intersection="City-Wide",
            dependencies=[len(steps)]
        ))
        
        return steps
