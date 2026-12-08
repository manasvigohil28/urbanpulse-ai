# =============================================
# ENGINE: dashboard_service.py
# Mission Control Orchestrator.
# =============================================

from datetime import datetime, timezone

from app.core.logging import get_logger, log_engine_call
from app.schemas.dashboard import (
    Alert, CityHealth, DashboardState, KPIMetric,
    RecentEvent, SignalRecommendation, SystemStatus,
)
from app.schemas.common import AIDecisionTrace, ExpectedImpact
from app.ai import get_engine

logger = get_logger("DashboardEngine")

class DashboardService:
    @log_engine_call(logger, "get_dashboard_state")
    def get_dashboard_state(self) -> DashboardState:
        engine = get_engine()
        city_state = engine.state.latest_city_state
        m = engine.state.latest_mission
        
        # We need a mission object. It could be inside active_missions.
        active_mission = None
        if m and hasattr(m, "active_missions") and m.active_missions:
            first_key = list(m.active_missions.keys())[0]
            active_mission = m.active_missions[first_key]
        elif m and hasattr(m, "metadata"):
            active_mission = m
            
        # If no live states yet, return a safe fallback or loading state
        if not city_state:
            return self._get_fallback_state()
            
        if not active_mission:
            return self._get_fallback_state()

        m = active_mission
        mission_status = m.metadata.priority_level

        alerts = [
            Alert(
                id=m.metadata.mission_id,
                severity="critical" if m.metadata.priority_level == "CRITICAL" else "medium",
                type="congestion",
                title=f"AI Mission: {m.mission_brief}",
                description=m.mission_brief,
                location=best_context.camera_id,
                zone="AI Controlled Zone",
                timestamp=m.metadata.generated_at,
                confidence=95,
                ai_recommendation=m.execution_plan[0].action if m.execution_plan else "Optimize flow",
                status="unread",
                decision_trace=AIDecisionTrace(
                    recommendation=m.execution_plan[0].action if m.execution_plan else "",
                    confidence=0.95,
                    reasoning=[r.logic for r in m.reasoning_tree] if hasattr(m, "reasoning_tree") else [],
                    expected_impact=ExpectedImpact(
                        delay_reduction=f"-{m.expected_impact.delay_reduction_pct}%" if hasattr(m, "expected_impact") else "-10%",
                        co2_saved=f"-{m.expected_impact.co2_reduction_pct}%" if hasattr(m, "expected_impact") else "-5%",
                        vehicles_affected=100
                    )
                )
            )
        ]

        recs = []
        for step in m.execution_plan:
            recs.append(SignalRecommendation(
                id=f"rec-{step.step_number}",
                intersection=step.target_intersection,
                action=step.action,
                impact="High",
                time_saved="N/A",
                status="pending",
                confidence=90
            ))

        return DashboardState(
            city_health=CityHealth(score=85, label="GOOD", trend="stable", color="emerald"),
            system_status=SystemStatus(
                intersections={"total": engine.state.camera_count, "active": engine.state.camera_count, "offline": 0},
                cameras={"total": engine.state.camera_count, "online": engine.state.camera_count, "offline": 0},
                signals={"total": engine.state.camera_count, "aiControlled": engine.state.camera_count, "manual": 0},
                ai_confidence=95.0,
                data_freshness="live",
                shift="AI Runtime",
                operator="UrbanPulse AI Engine",
                city="Smart City"
            ),
            kpis=self._get_dynamic_kpis(engine.metrics),
            alerts=alerts,
            recent_events=[],
            signal_recommendations=recs,
            generated_at=datetime.now(timezone.utc).isoformat(),
            mission_status=mission_status
        )

    def _get_dynamic_kpis(self, metrics) -> list[KPIMetric]:
        return [
            KPIMetric(
                id="ai-latency", label="AI Pipeline Latency",
                value=f"{metrics.average_latency:.1f}", unit="ms", delta=0, delta_label="live",
                trend="stable", positive=True, color="blue", sparkline=[]
            ),
            KPIMetric(
                id="ai-fps", label="Pipeline FPS",
                value=f"{metrics.fps:.1f}", unit="fps", delta=0, delta_label="live",
                trend="up", positive=True, color="green", sparkline=[]
            )
        ]

    def _get_fallback_state(self) -> DashboardState:
        return DashboardState(
            city_health=CityHealth(score=0, label="LOADING", trend="N/A", color="gray"),
            system_status=SystemStatus(
                intersections={"total": 0, "active": 0, "offline": 0},
                cameras={"total": 0, "online": 0, "offline": 0},
                signals={"total": 0, "aiControlled": 0, "manual": 0},
                ai_confidence=0,
                data_freshness="initializing",
                shift="System Startup",
                operator="System",
                city="Loading"
            ),
            kpis=[], alerts=[], recent_events=[], signal_recommendations=[],
            generated_at=datetime.now(timezone.utc).isoformat(),
            mission_status="NOMINAL"
        )

dashboard_service = DashboardService()

