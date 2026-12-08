"""
UrbanPulse AI — Signal Optimization Engine Orchestrator
=======================================================
Consumes PredictedCityState, coordinates all optimization modules, and outputs OptimizedCitySignals.
"""
import datetime
from typing import List

from shared.schemas.prediction import PredictedCityState
from shared.schemas.optimization import OptimizedCitySignals, OptimizedIntersection

from optimization.signal_state import SignalStateManager
from optimization.intersection_model import IntersectionModel
from optimization.traffic_pressure import TrafficPressureEngine
from optimization.phase_optimizer import SignalPhaseOptimizer
from optimization.green_time_allocator import GreenTimeAllocator
from optimization.coordination_engine import CoordinationEngine
from optimization.impact_estimator import ImpactEstimator
from optimization.optimization_summary import OptimizationSummaryGenerator

class OptimizationEngine:
    def __init__(self):
        self.state_manager = SignalStateManager()
        self.model = IntersectionModel()
        self.pressure_engine = TrafficPressureEngine()
        self.phase_optimizer = SignalPhaseOptimizer()
        self.allocator = GreenTimeAllocator()
        self.coordination = CoordinationEngine()
        self.impact = ImpactEstimator()
        self.summary_gen = OptimizationSummaryGenerator()

    def process(self, predicted_city_state: PredictedCityState) -> OptimizedCitySignals:
        optimized_intersections: List[OptimizedIntersection] = []
        
        # We need all snapshots available for coordination context
        all_snaps = predicted_city_state.intersections

        for snap in all_snaps:
            # 1. Gather current state and constraints
            current_plan = self.state_manager.get_current_plan(snap.name)
            constraints = self.model.get_constraints(snap.name)
            
            # 2. Calculate Pressure
            pressure = self.pressure_engine.calculate_pressure(snap)
            priority = self.pressure_engine.get_priority(pressure)
            
            # 3. Optimize Phases
            ratios = self.phase_optimizer.optimize_ratios(pressure)
            
            # 4. Allocate Green Time
            optimized_plan = self.allocator.allocate(ratios, constraints)
            
            # 5. Coordination (Green Wave)
            coord = self.coordination.evaluate(snap, all_snaps)
            
            # 6. Impact Estimation
            impact = self.impact.estimate(current_plan, optimized_plan, pressure, coord)
            
            # 7. Reasoning Generator (simple heuristic reasons)
            reasons = []
            if pressure > 60: reasons.append(f"High traffic pressure detected ({round(pressure,1)}/100)")
            if snap.prediction.prediction_15min.risk_level.value in ["HIGH", "CRITICAL"]:
                reasons.append(f"Predicted LOS {snap.prediction.prediction_15min.future_los} within 15 minutes")
            if any(i == "Emergency Vehicle" for i in snap.observation.incidents):
                reasons.append("Emergency vehicle corridor active")
            if coord.green_wave:
                reasons.append(f"Synchronizing with {coord.next_intersection} to create Green Wave")
                
            opt_int = OptimizedIntersection(
                intersection=snap.name,
                traffic_pressure=pressure,
                priority=priority,
                current_signal_plan=current_plan,
                optimized_signal_plan=optimized_plan,
                coordination=coord,
                expected_impact=impact,
                reasoning=reasons
            )
            
            optimized_intersections.append(opt_int)

        # 8. Summary Generation
        summary = self.summary_gen.generate(optimized_intersections)

        now = datetime.datetime.now(datetime.timezone.utc)
        return OptimizedCitySignals(
            timestamp=now.isoformat(),
            summary=summary,
            intersections=optimized_intersections
        )
