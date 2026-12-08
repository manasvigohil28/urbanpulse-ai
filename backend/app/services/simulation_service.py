# =============================================
# ENGINE: simulation_service.py
# Simulation Engine — Monte Carlo placeholder.
# Future: discrete-event simulation (SUMO / custom engine) replaces internals.
# =============================================

from datetime import datetime, timezone

from app.core.logging import get_logger, log_engine_call
from app.schemas.simulate import (
    SavedScenario, ScenarioTypeSchema, SimulateResponse,
    SimulationComparison, SimulationMetrics, SimulationRunResult,
)

logger = get_logger("SimulationEngine")


class SimulationEngine:
    """
    Simulation Engine.
    Phase 1: returns realistic mock before/after SimulationComparisons.
    Phase 4: SUMO or discrete-event engine replaces _run_monte_carlo().
             SimulationComparison contract remains unchanged.
    """

    @log_engine_call(logger, "get_simulate_data")
    def get_simulate_data(self) -> SimulateResponse:
        return SimulateResponse(
            scenario_types=self.get_scenario_types(),
            saved_scenarios=self.get_saved_scenarios(),
            chart_data=self._get_chart_data(),
        )

    def get_scenario_types(self) -> list[ScenarioTypeSchema]:
        return [
            ScenarioTypeSchema(id="infrastructure", label="Infrastructure Change",
                               desc="Model new roads, bridges, or lane modifications", icon="🏗️"),
            ScenarioTypeSchema(id="event",          label="Event Simulation",
                               desc="Model traffic impact of concerts, matches, or rallies", icon="🎯"),
            ScenarioTypeSchema(id="policy",         label="Policy Test",
                               desc="Test congestion pricing, bus lanes, or pedestrian zones", icon="📋"),
            ScenarioTypeSchema(id="emergency",      label="Emergency Response",
                               desc="Simulate disaster or major incident scenarios", icon="🚨"),
        ]

    def get_saved_scenarios(self) -> list[SavedScenario]:
        return [
            SavedScenario(
                id="scn-001", name="Bus-Only Lane — MG Road",
                type="policy", status="complete", iterations=500,
                co2_impact="-18%", delay_impact="-12%", throughput_impact="+11%",
                date="2 days ago", ai_rank=1,
                comparison=SimulationComparison(
                    scenario="Bus-Only Lane — MG Road",
                    baseline=SimulationMetrics(
                        avg_delay_minutes=18.0, throughput_vph=5200,
                        co2_tonnes_day=42.0,
                        los_distribution={"A": 0.37, "B": 0.23, "C": 0.18, "D": 0.12, "E": 0.06, "F": 0.04},
                    ),
                    modified=SimulationMetrics(
                        avg_delay_minutes=15.8, throughput_vph=5772,
                        co2_tonnes_day=34.4,
                        los_distribution={"A": 0.44, "B": 0.26, "C": 0.16, "D": 0.09, "E": 0.04, "F": 0.01},
                    ),
                    delta_delay=-2.2, delta_throughput=572, delta_co2=-7.6,
                    delta_delay_pct="-12%", delta_throughput_pct="+11%", delta_co2_pct="-18%",
                ),
            ),
            SavedScenario(
                id="scn-002", name="Metro Phase 3 Corridor Impact",
                type="infrastructure", status="complete", iterations=1000,
                co2_impact="-34%", delay_impact="-28%", throughput_impact="+22%",
                date="1 week ago", ai_rank=2,
                comparison=SimulationComparison(
                    scenario="Metro Phase 3 Corridor Impact",
                    baseline=SimulationMetrics(
                        avg_delay_minutes=18.0, throughput_vph=5200,
                        co2_tonnes_day=42.0,
                        los_distribution={"A": 0.37, "B": 0.23, "C": 0.18, "D": 0.12, "E": 0.06, "F": 0.04},
                    ),
                    modified=SimulationMetrics(
                        avg_delay_minutes=13.0, throughput_vph=6344,
                        co2_tonnes_day=27.7,
                        los_distribution={"A": 0.52, "B": 0.24, "C": 0.14, "D": 0.07, "E": 0.02, "F": 0.01},
                    ),
                    delta_delay=-5.0, delta_throughput=1144, delta_co2=-14.3,
                    delta_delay_pct="-28%", delta_throughput_pct="+22%", delta_co2_pct="-34%",
                ),
            ),
            SavedScenario(
                id="scn-003", name="Wankhede Match — Evening Rush",
                type="event", status="complete", iterations=250,
                co2_impact="+22%", delay_impact="+41%", throughput_impact="-18%",
                date="3 days ago", ai_rank=3,
                comparison=SimulationComparison(
                    scenario="Wankhede Match — Evening Rush",
                    baseline=SimulationMetrics(
                        avg_delay_minutes=18.0, throughput_vph=5200,
                        co2_tonnes_day=42.0,
                        los_distribution={"A": 0.37, "B": 0.23, "C": 0.18, "D": 0.12, "E": 0.06, "F": 0.04},
                    ),
                    modified=SimulationMetrics(
                        avg_delay_minutes=25.4, throughput_vph=4264,
                        co2_tonnes_day=51.2,
                        los_distribution={"A": 0.12, "B": 0.18, "C": 0.22, "D": 0.24, "E": 0.14, "F": 0.10},
                    ),
                    delta_delay=7.4, delta_throughput=-936, delta_co2=9.2,
                    delta_delay_pct="+41%", delta_throughput_pct="-18%", delta_co2_pct="+22%",
                ),
            ),
        ]

    def run_simulation(self, params: dict) -> SimulationRunResult:
        logger.info(f"→ Running simulation with params: {params}")
        comparison = SimulationComparison(
            scenario=params.get("name", "Custom Scenario"),
            baseline=SimulationMetrics(
                avg_delay_minutes=18.0, throughput_vph=5200,
                co2_tonnes_day=42.0,
                los_distribution={"A": 0.37, "B": 0.23, "C": 0.18, "D": 0.12, "E": 0.06, "F": 0.04},
            ),
            modified=SimulationMetrics(
                avg_delay_minutes=12.0, throughput_vph=6500,
                co2_tonnes_day=27.0,
                los_distribution={"A": 0.50, "B": 0.25, "C": 0.14, "D": 0.07, "E": 0.03, "F": 0.01},
            ),
            delta_delay=-6.0, delta_throughput=1300, delta_co2=-15.0,
            delta_delay_pct="-33%", delta_throughput_pct="+25%", delta_co2_pct="-36%",
        )
        return SimulationRunResult(
            id=f"scn-{int(datetime.now().timestamp())}",
            status="complete",
            iterations=params.get("iterations", 500),
            comparison=comparison,
            processing_time="2.8s",
            completed_at=datetime.now(timezone.utc).isoformat(),
        )

    def get_results(self, scenario_id: str) -> dict:
        scenarios = {s.id: s for s in self.get_saved_scenarios()}
        if scenario_id in scenarios:
            return scenarios[scenario_id].model_dump()
        return {}

    def _get_chart_data(self) -> list[dict]:
        """Recharts-compatible comparison chart data."""
        return [
            {"scenario": "Baseline",       "delay": 18, "throughput": 5200, "co2": 42},
            {"scenario": "Bus Lane",       "delay": 15, "throughput": 5800, "co2": 34},
            {"scenario": "Signal Opt",     "delay": 12, "throughput": 6100, "co2": 28},
            {"scenario": "Metro + Signal", "delay": 10, "throughput": 6500, "co2": 22},
        ]


# ── Singleton ────────────────────────────────────────────────────────────────
simulation_engine = SimulationEngine()
