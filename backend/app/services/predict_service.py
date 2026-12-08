# =============================================
# ENGINE: predict_service.py
# Prediction Engine.
# Maps PredictedCityState (ai-engine) onto the API contract.
# =============================================

from datetime import datetime, timezone

from app.core.logging import get_logger, log_engine_call
from app.schemas.common import AIDecisionTrace, ExpectedImpact
from app.schemas.predict import (
    EventImpact, Intersection, LOSBucket, PredictResponse,
    PredictionResult, TrafficVolumePoint,
)
from app.ai import get_engine

logger = get_logger("PredictionEngine")

LOS_GRADES = ["A", "B", "C", "D", "E", "F"]
LOS_LABELS = {
    "A": "Free Flow", "B": "Reasonably Free", "C": "Stable",
    "D": "Approaching Unstable", "E": "Unstable", "F": "Breakdown",
}
LOS_COLORS = {
    "A": "#10B981", "B": "#34D399", "C": "#FBBF24",
    "D": "#FB923C", "E": "#EF4444", "F": "#7F1D1D",
}


def _grade(value: str | None) -> str:
    """Coerce an engine LOS value into the single A–F letter the schema requires."""
    if value:
        letter = str(value).strip().upper()[:1]
        if letter in LOS_GRADES:
            return letter
    return "C"


class PredictionEngine:
    @log_engine_call(logger, "get_predict_data")
    def get_predict_data(self) -> PredictResponse:
        snapshots = self._snapshots()
        return PredictResponse(
            predictions=self.get_congestion_predictions(snapshots),
            traffic_volume=self.get_traffic_volume(),
            intersections=self.get_top_intersections(snapshots),
            los_distribution=self.get_los_distribution(snapshots),
        )

    def _snapshots(self) -> list:
        state = get_engine().state.latest_prediction
        return list(getattr(state, "intersections", None) or [])

    # ── Congestion forecasts ─────────────────────────────────────────────────

    def get_congestion_predictions(self, snapshots=None) -> list[PredictionResult]:
        engine = get_engine()
        snapshots = self._snapshots() if snapshots is None else snapshots
        if not snapshots:
            return self._get_fallback_predictions()

        configs = {}
        if engine.camera_manager and engine.camera_manager._engine_manager:
            configs = engine.camera_manager._engine_manager.configs

        results: list[PredictionResult] = []
        for snap in snapshots:
            name = snap.name
            pred = snap.prediction
            obs = snap.observation
            if pred is None:
                continue

            window = pred.prediction_15min
            cfg = configs.get(name)
            improvement = pred.expected_improvement

            results.append(
                PredictionResult(
                    id=f"pred-{name.lower().replace(' ', '-')}",
                    zone=(getattr(cfg, "zone_type", "commercial").title() if cfg else "Commercial"),
                    current_los=_grade(getattr(obs, "los", None)),
                    predicted_los=_grade(window.future_los),
                    horizon_minutes=15,
                    congestion_risk=min(1.0, max(0.0, window.congestion_probability)),
                    eta_change_minutes=round(window.travel_time_s / 60.0, 1),
                    confidence=min(1.0, max(0.0, pred.confidence.overall_score)),
                    severity=str(window.severity).lower(),
                    affected_intersections=[name],
                    lat=getattr(cfg, "lat", None) if cfg else None,
                    lng=getattr(cfg, "lng", None) if cfg else None,
                    decision_trace=AIDecisionTrace(
                        recommendation=(pred.recommended_actions[0]
                                        if pred.recommended_actions else "Monitor conditions"),
                        confidence=min(1.0, max(0.0, pred.confidence.overall_score)),
                        reasoning=list(pred.reasoning.top_factors or []),
                        expected_impact=ExpectedImpact(
                            delay_reduction=self._pct(improvement.delay_percent_change),
                            co2_saved=self._pct(improvement.co2_percent_change),
                            vehicles_affected=getattr(obs, "vehicle_count", 0),
                            resolution_eta_minutes=15,
                        ),
                    ),
                )
            )
        return results or self._get_fallback_predictions()

    @staticmethod
    def _pct(value) -> str:
        if value is None:
            return "0%"
        return f"{value:+.0f}%"

    def _get_fallback_predictions(self) -> list[PredictionResult]:
        return [
            PredictionResult(
                id="pred-initialising", zone="Initialising",
                current_los="C", predicted_los="C",
                horizon_minutes=15, congestion_risk=0.0,
                eta_change_minutes=0.0, confidence=0.0,
                severity="low", affected_intersections=[],
                lat=23.0225, lng=72.5714,
                decision_trace=AIDecisionTrace(
                    recommendation="AI engine warming up",
                    confidence=0.0, reasoning=[],
                    expected_impact=ExpectedImpact(
                        delay_reduction="0%", co2_saved="0%",
                        vehicles_affected=0, resolution_eta_minutes=0,
                    ),
                ),
            )
        ]

    # ── Supporting views ─────────────────────────────────────────────────────

    def get_traffic_volume(self) -> list[TrafficVolumePoint]:
        """
        Hourly city volume. The runtime keeps only a short in-memory window
        (no time-series store yet), so this is built from the recent cycle
        history and padded with the running average.
        """
        engine = get_engine()
        history = list(engine.state._historical_city_states)
        if not history:
            return []

        points: list[TrafficVolumePoint] = []
        step = max(1, len(history) // 8)
        sampled = history[::step][-8:]
        baseline = int(sum(cs.total_vehicles for cs in history) / len(history))

        for i, cs in enumerate(sampled):
            points.append(TrafficVolumePoint(
                time=f"T-{(len(sampled) - 1 - i) * 5}s",
                vehicles=cs.total_vehicles,
                baseline=baseline,
                current=(i == len(sampled) - 1),
            ))
        return points

    def get_top_intersections(self, snapshots=None, limit: int = 10) -> list[Intersection]:
        engine = get_engine()
        snapshots = self._snapshots() if snapshots is None else snapshots
        if not snapshots:
            return []

        configs = {}
        if engine.camera_manager and engine.camera_manager._engine_manager:
            configs = engine.camera_manager._engine_manager.configs

        rows = []
        for snap in snapshots:
            obs, pred = snap.observation, snap.prediction
            if obs is None:
                continue
            risk = pred.prediction_15min.congestion_probability if pred else 0.0
            rows.append((risk, snap.name, obs, configs.get(snap.name)))

        rows.sort(key=lambda r: r[0], reverse=True)

        out: list[Intersection] = []
        for rank, (risk, name, obs, cfg) in enumerate(rows[:limit], start=1):
            out.append(Intersection(
                rank=rank,
                name=name,
                zone=(getattr(cfg, "zone_type", "commercial").title() if cfg else "Commercial"),
                los=_grade(obs.los),
                delay=f"{obs.queue_length} veh queued",
                ai=True,
                lat=getattr(cfg, "lat", None) if cfg else None,
                lng=getattr(cfg, "lng", None) if cfg else None,
            ))
        return out

    def get_los_distribution(self, snapshots=None) -> list[LOSBucket]:
        """Live LOS spread across the camera network."""
        snapshots = self._snapshots() if snapshots is None else snapshots
        counts = {g: 0 for g in LOS_GRADES}
        for snap in snapshots:
            if snap.observation is not None:
                counts[_grade(snap.observation.los)] += 1

        total = sum(counts.values())
        return [
            LOSBucket(
                grade=g,
                label=LOS_LABELS[g],
                count=counts[g],
                color=LOS_COLORS[g],
                percentage=round(counts[g] / total * 100, 1) if total else 0.0,
            )
            for g in LOS_GRADES
        ]

    def get_event_impact(self, event_params: dict) -> EventImpact:
        logger.info(f"-> Computing event impact for: {event_params}")
        snapshots = self._snapshots()
        risk = max((s.prediction.prediction_15min.congestion_probability
                    for s in snapshots if s.prediction), default=0.0)
        return EventImpact(
            event_id="evt-live",
            impact="high" if risk > 0.66 else "medium" if risk > 0.33 else "low",
            surge_percent=round(risk * 100, 1),
            los_change=f"{_grade(snapshots[0].observation.los) if snapshots else 'C'} -> "
                       f"{_grade(snapshots[0].prediction.prediction_15min.future_los) if snapshots and snapshots[0].prediction else 'C'}",
            recommendation="Pre-emptively extend green time on the loaded approach",
            decision_trace=AIDecisionTrace(
                recommendation="Pre-emptively extend green time on the loaded approach",
                confidence=round(risk, 2),
                reasoning=[f"Peak 15-minute congestion probability across network: {risk:.0%}"],
                expected_impact=ExpectedImpact(
                    delay_reduction="0%", co2_saved="0%",
                    vehicles_affected=0, resolution_eta_minutes=15,
                ),
            ),
        )


prediction_engine = PredictionEngine()
