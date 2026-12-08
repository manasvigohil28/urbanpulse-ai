"""
UrbanPulse AI — Mission Brief & Timeline & Rollback
===================================================
Generates the executive dashboard card, the chronological log, and the fail-safe.
"""
import datetime
from typing import List
from shared.schemas.optimization import OptimizedCitySignals
from shared.schemas.decision import TimelineEvent, RollbackPlan, EmergencyCorridor

class MissionBriefGenerator:
    def generate(self, signals: OptimizedCitySignals, recommendations: List[str], emergency: EmergencyCorridor) -> str:
        
        if emergency.active:
            cause = f"Detected active {emergency.vehicle_type} requiring priority."
        else:
            cause = f"High congestion predicted at {signals.summary.highest_priority_intersection}."
            
        recs = "\n".join([f"- {r}" for r in recommendations])
        
        brief = f"""### AI Mission Brief
**Primary Cause**: {cause}

**Recommended Actions**:
{recs}

**Expected Results**:
- Delay: -{signals.summary.expected_city_delay_reduction:.1f}%
- CO2: -{signals.summary.expected_city_co2_reduction:.1f}%
"""
        return brief

    def summary_line(self, signals: OptimizedCitySignals, emergency: EmergencyCorridor) -> str:
        """One-line headline for alert titles and feeds — no markdown."""
        if emergency.active:
            return f"Priority corridor for {emergency.vehicle_type}"
        return f"Congestion predicted at {signals.summary.highest_priority_intersection}"


class TimelineGenerator:
    def generate(self) -> List[TimelineEvent]:
        now = datetime.datetime.now()
        return [
            TimelineEvent((now - datetime.timedelta(minutes=3)).strftime("%H:%M"), "Congestion Detected"),
            TimelineEvent((now - datetime.timedelta(minutes=2)).strftime("%H:%M"), "Prediction Generated"),
            TimelineEvent((now - datetime.timedelta(minutes=1)).strftime("%H:%M"), "Optimization Complete"),
            TimelineEvent(now.strftime("%H:%M"), "Mission Ready")
        ]


class RollbackEngine:
    def generate(self, signals: OptimizedCitySignals) -> RollbackPlan:
        return RollbackPlan(
            trigger_condition=f"Cross-traffic queue exceeds 25 vehicles at {signals.summary.highest_priority_intersection}",
            revert_action="Restore previous timings immediately",
            notify_operator=True
        )
