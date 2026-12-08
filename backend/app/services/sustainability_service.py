# =============================================
# ENGINE: sustainability_service.py
# Sustainability Engine — CO₂, NOₓ, PM2.5, attribution, compliance.
# Future: real sensor feeds + emission calculation models.
# =============================================

from app.core.logging import get_logger, log_engine_call
from app.schemas.measure import (
    EmissionAttribution, EmissionDataPoint, MeasureResponse,
    SustainabilityMetrics, WeeklyEmissionPoint,
)

logger = get_logger("SustainabilityEngine")


class SustainabilityEngine:
    """
    Sustainability Engine.
    Phase 1: representative mock emission data.
    Phase 3: CPCB sensor API and emission models replace internals.
    """

    @log_engine_call(logger, "get_measure_data")
    def get_measure_data(self) -> MeasureResponse:
        metrics = self.get_metrics()
        return MeasureResponse(
            metrics=metrics,
            hourly_data=self.get_emission_data(),
            weekly_data=self.get_weekly_data(),
            attribution=self.get_attribution(),
            compliance_status="COMPLIANT" if metrics.co2_today_tonnes < metrics.co2_target_tonnes else "AT_RISK",
        )

    def get_metrics(self) -> SustainabilityMetrics:
        return SustainabilityMetrics(
            co2_today_tonnes=42.7,
            co2_target_tonnes=55.0,
            co2_avoided_tonnes=12.4,
            nox_level="Moderate",
            pm25_ugm3=68.0,
            pm25_grade="Moderate",
            trees_equivalent=412,
            weekly_reduction_pct=8.2,
        )

    def get_emission_data(self) -> list[EmissionDataPoint]:
        return [
            EmissionDataPoint(hour="06:00", co2=18.2, nox=4.1, pm25=2.8, avoided=3.2),
            EmissionDataPoint(hour="07:00", co2=34.6, nox=7.8, pm25=5.1, avoided=6.8),
            EmissionDataPoint(hour="08:00", co2=42.1, nox=9.4, pm25=6.3, avoided=8.4),
            EmissionDataPoint(hour="09:00", co2=38.7, nox=8.6, pm25=5.8, avoided=7.6),
            EmissionDataPoint(hour="10:00", co2=31.2, nox=7.0, pm25=4.7, avoided=6.1, current=True),
        ]

    def get_weekly_data(self) -> list[WeeklyEmissionPoint]:
        return [
            WeeklyEmissionPoint(day="Mon", co2=48.2, avoided=8.4),
            WeeklyEmissionPoint(day="Tue", co2=52.1, avoided=6.2),
            WeeklyEmissionPoint(day="Wed", co2=44.8, avoided=10.8),
            WeeklyEmissionPoint(day="Thu", co2=51.3, avoided=7.1),
            WeeklyEmissionPoint(day="Fri", co2=58.6, avoided=5.8),
            WeeklyEmissionPoint(day="Sat", co2=39.2, avoided=14.2),
            WeeklyEmissionPoint(day="Sun", co2=31.4, avoided=18.6),
        ]

    def get_attribution(self) -> list[EmissionAttribution]:
        return [
            EmissionAttribution(action="Signal Timing AI",   saved=18.4),
            EmissionAttribution(action="Green Corridors",    saved=8.2),
            EmissionAttribution(action="Route Optimization", saved=7.6),
            EmissionAttribution(action="Incident Response",  saved=4.1),
            EmissionAttribution(action="Dynamic Speed Mgmt", saved=3.2),
        ]


# ── Singleton ────────────────────────────────────────────────────────────────
sustainability_engine = SustainabilityEngine()
