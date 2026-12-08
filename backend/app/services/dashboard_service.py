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

        brief = m.mission_brief or ""
        # "**Primary Cause**: <text>" is the one line worth showing as a title
        headline = next(
            (ln.split(":", 1)[1].strip()
             for ln in brief.splitlines()
             if "Primary Cause" in ln and ":" in ln),
            "AI mission active",
        )
        # Strip markdown so the description reads cleanly in a plain-text UI
        body = "\n".join(
            ln.replace("**", "").replace("### ", "").strip()
            for ln in brief.splitlines() if ln.strip()
        )

        alerts = [
            Alert(
                id=m.metadata.mission_id,
                severity="critical" if m.metadata.priority_level == "CRITICAL" else "medium",
                type="congestion",
                title=headline,
                description=body,
                location=(m.execution_plan[0].target_intersection
                          if m.execution_plan else "City-wide"),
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
                        delay_reduction=f"-{m.expected_impact.delay_reduction_percent:.0f}%",
                        co2_saved=f"-{m.expected_impact.co2_reduction_percent:.0f}%",
                        vehicles_affected=city_state.total_vehicles,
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

        score = round(city_state.city_health_score)
        if score >= 80:
            label, color = "GOOD", "emerald"
        elif score >= 60:
            label, color = "FAIR", "amber"
        elif score >= 40:
            label, color = "STRAINED", "orange"
        else:
            label, color = "CRITICAL", "red"

        return DashboardState(
            city_health=CityHealth(score=score, label=label, trend="live", color=color),
            system_status=SystemStatus(
                intersections={"total": engine.state.camera_count, "active": engine.state.camera_count, "offline": 0},
                cameras={"total": engine.state.camera_count, "online": engine.state.camera_count, "offline": 0},
                signals={"total": engine.state.camera_count, "aiControlled": engine.state.camera_count, "manual": 0},
                ai_confidence=round(getattr(m.metadata, "confidence", 0.9) * 100, 1)
                if isinstance(getattr(m.metadata, "confidence", 0.9), float) else 90.0,
                data_freshness="live",
                shift="AI Runtime",
                operator="UrbanPulse AI Engine",
                city="Smart City"
            ),
            kpis=self._get_dynamic_kpis(engine.metrics, city_state),
            alerts=alerts,
            recent_events=[],
            signal_recommendations=recs,
            generated_at=datetime.now(timezone.utc).isoformat(),
            mission_status=mission_status
        )

    def _get_dynamic_kpis(self, metrics, city_state=None) -> list[KPIMetric]:
        kpis = []
        if city_state is not None:
            kpis += [
                KPIMetric(
                    id="vehicles", label="Vehicles Tracked",
                    value=str(city_state.total_vehicles), unit="", delta=0,
                    delta_label="live", trend="stable", positive=True,
                    color="cyan", sparkline=[],
                ),
                KPIMetric(
                    id="avg-speed", label="Avg City Speed",
                    value=f"{city_state.average_city_speed_kmh:.1f}", unit="km/h", delta=0,
                    delta_label="live", trend="stable", positive=True,
                    color="emerald", sparkline=[],
                ),
                KPIMetric(
                    id="critical", label="Critical Junctions",
                    value=str(len(city_state.critical_intersections)), unit="", delta=0,
                    delta_label="live", trend="stable",
                    positive=len(city_state.critical_intersections) == 0,
                    color="amber", sparkline=[],
                ),
            ]
        return kpis + [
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

