# =============================================
# ENGINE: optimize_service.py
# Optimization Engine.
# Maps OptimizedCitySignals (ai-engine) onto the API contract.
# =============================================

from app.core.logging import get_logger, log_engine_call
from app.schemas.common import AIDecisionTrace, ExpectedImpact
from app.schemas.optimize import OptimizationResult, OptimizeResponse, SignalPhase
from app.ai import get_engine

logger = get_logger("OptimizationEngine")

# Conversion constants for turning the optimizer's percentage improvements into
# absolute figures. Derived from standard urban-cycle assumptions, NOT measured
# on this deployment — they are clearly estimates and labelled as such in the UI.
IDLE_FUEL_L_PER_VEH_HOUR = 0.9      # litres burned per vehicle per idling hour
CO2_KG_PER_LITRE_PETROL  = 2.31     # kg CO2 per litre combusted
ASSUMED_CYCLES_PER_HOUR  = 40


class OptimizationEngine:
    @log_engine_call(logger, "get_optimize_data")
    def get_optimize_data(self) -> OptimizeResponse:
        recommendations = self._build_recommendations()
        signals_total = len(recommendations)
        ai_controlled = sum(1 for r in recommendations if r.control_mode == "ai")

        avg_delay = (sum(r.delay_reduction_percent for r in recommendations) / signals_total
                     if signals_total else 0.0)
        avg_throughput = (sum(r.throughput_gain_percent for r in recommendations) / signals_total
                          if signals_total else 0.0)

        return OptimizeResponse(
            recommendations=recommendations,
            total_delay_reduction=round(avg_delay, 1),
            total_co2_saved_kg=round(sum(r.co2_saved_kg for r in recommendations), 1),
            signals_optimized=ai_controlled,
            signals_manual=signals_total - ai_controlled,
            network_efficiency=round(min(1.0, max(0.0, avg_throughput / 100.0)), 2),
        )

    def _build_recommendations(self) -> list[OptimizationResult]:
        engine = get_engine()
        state = engine.state.latest_optimization
        intersections = list(getattr(state, "intersections", None) or [])
        if not intersections:
            return self._get_fallback_recommendations()

        configs = {}
        if engine.camera_manager and engine.camera_manager._engine_manager:
            configs = engine.camera_manager._engine_manager.configs

        observations = engine.state.latest_observations or {}
        results: list[OptimizationResult] = []

        for item in intersections:
            name = item.intersection
            current = item.current_signal_plan
            optimized = item.optimized_signal_plan
            impact = item.expected_impact
            cfg = configs.get(name)
            obs = observations.get(name)

            current_cycle = self._cycle(current)
            optimized_cycle = self._cycle(optimized)

            plan = [
                SignalPhase(direction="northbound", green_s=optimized.north_green,
                            red_s=max(0, optimized_cycle - optimized.north_green)),
                SignalPhase(direction="southbound", green_s=optimized.south_green,
                            red_s=max(0, optimized_cycle - optimized.south_green)),
                SignalPhase(direction="eastbound", green_s=optimized.east_green,
                            red_s=max(0, optimized_cycle - optimized.east_green)),
                SignalPhase(direction="westbound", green_s=optimized.west_green,
                            red_s=max(0, optimized_cycle - optimized.west_green)),
            ]

            vehicles = getattr(obs, "vehicle_count", 0) if obs else 0
            vph = vehicles * ASSUMED_CYCLES_PER_HOUR
            fuel_saved = round(
                vph * IDLE_FUEL_L_PER_VEH_HOUR * (impact.fuel_saved_percent / 100.0) / 60.0, 1
            )

            reasoning = list(item.reasoning or [])
            if item.coordination.green_wave and item.coordination.next_intersection:
                reasoning.append(
                    f"Green wave to {item.coordination.next_intersection} at "
                    f"{item.coordination.recommended_speed_kmh} km/h "
                    f"(offset {item.coordination.offset_seconds}s)"
                )

            results.append(
                OptimizationResult(
                    intersection_id=name.lower().replace(" ", "-"),
                    intersection_name=name,
                    zone=(getattr(cfg, "zone_type", "commercial").title() if cfg else "Commercial"),
                    control_mode="ai",
                    current_cycle_s=current_cycle,
                    optimized_cycle_s=optimized_cycle,
                    signal_plan=plan,
                    delay_reduction_percent=round(impact.delay_reduction_percent, 1),
                    throughput_gain_percent=round(impact.average_speed_gain_percent, 1),
                    fuel_saved_liters=fuel_saved,
                    co2_saved_kg=round(fuel_saved * CO2_KG_PER_LITRE_PETROL, 1),
                    vehicles_per_hour=vph,
                    # The optimizer exposes traffic pressure rather than a
                    # confidence score; map pressure onto a confidence band.
                    confidence=round(min(0.99, 0.60 + item.traffic_pressure / 250.0), 2),
                    status="pending",
                    decision_trace=AIDecisionTrace(
                        recommendation=(
                            f"{item.priority} priority - retime cycle "
                            f"{current_cycle}s -> {optimized_cycle}s"
                        ),
                        confidence=round(min(0.99, 0.60 + item.traffic_pressure / 250.0), 2),
                        reasoning=reasoning,
                        expected_impact=ExpectedImpact(
                            delay_reduction=f"-{impact.delay_reduction_percent:.0f}%",
                            co2_saved=f"-{impact.co2_reduction_percent:.0f}%",
                            fuel_saved_liters=fuel_saved,
                            vehicles_affected=vph,
                            resolution_eta_minutes=max(1, optimized_cycle // 60 or 1),
                        ),
                    ),
                )
            )
        return results

    @staticmethod
    def _cycle(plan) -> int:
        return int(plan.north_green + plan.south_green + plan.east_green + plan.west_green)

    def _get_fallback_recommendations(self) -> list[OptimizationResult]:
        return [
            OptimizationResult(
                intersection_id="initialising",
                intersection_name="AI engine warming up...",
                zone="Initialising",
                control_mode="ai",
                current_cycle_s=0, optimized_cycle_s=0,
                signal_plan=[],
                delay_reduction_percent=0.0, throughput_gain_percent=0.0,
                fuel_saved_liters=0.0, co2_saved_kg=0.0,
                vehicles_per_hour=0, confidence=0.0, status="pending",
                decision_trace=AIDecisionTrace(
                    recommendation="Awaiting first optimization cycle",
                    confidence=0.0, reasoning=[],
                    expected_impact=ExpectedImpact(
                        delay_reduction="0%", co2_saved="0%",
                        fuel_saved_liters=0.0, vehicles_affected=0,
                        resolution_eta_minutes=0,
                    ),
                ),
            )
        ]


optimization_engine = OptimizationEngine()
