"""
UrbanPulse AI — Decision Schemas
================================
Shared schemas for Phase 6 (AI Decision Execution & Digital Twin Engine).
Defines the structure for CityMissions, emergency corridors, and multi-agent reasoning.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional
import datetime

from shared.schemas.optimization import ImpactEstimate


class MissionStatus(str, Enum):
    DRAFT = "DRAFT"
    READY = "READY"
    PENDING_APPROVAL = "PENDING_APPROVAL"
    APPROVED = "APPROVED"
    EXECUTING = "EXECUTING"
    MONITORING = "MONITORING"
    COMPLETED = "COMPLETED"
    ROLLED_BACK = "ROLLED_BACK"
    FAILED = "FAILED"


class MissionType(str, Enum):
    ROUTINE_OPTIMIZATION = "ROUTINE_OPTIMIZATION"
    CONGESTION_RELIEF = "CONGESTION_RELIEF"
    EMERGENCY_CORRIDOR = "EMERGENCY_CORRIDOR"


@dataclass
class MissionMetadata:
    mission_id: str
    priority_score: float
    priority_level: str
    status: MissionStatus
    owner: str = "UrbanPulse AI"
    mission_type: MissionType = MissionType.ROUTINE_OPTIMIZATION
    generated_at: str = ""
    expires_at: str = ""


@dataclass
class ExecutionStep:
    step_number: int
    action: str
    target_intersection: str
    dependencies: List[int] = field(default_factory=list)


@dataclass
class RollbackPlan:
    trigger_condition: str
    revert_action: str
    notify_operator: bool = True


@dataclass
class TimelineEvent:
    timestamp: str
    event_name: str


@dataclass
class NodeState:
    intersection: str
    color_code: str  # e.g., "GREEN", "YELLOW", "RED"
    status_text: str


@dataclass
class DigitalTwinState:
    current_state: List[NodeState]
    expected_state: List[NodeState]


@dataclass
class RiskAssessment:
    risk_level: str
    potential_negative_impacts: List[str]


@dataclass
class AlternativePlan:
    plan_name: str
    description: str
    expected_impact: ImpactEstimate


@dataclass
class ReasoningNode:
    step: str
    logic: str


@dataclass
class MultiAgentSummary:
    traffic_agent_perspective: str
    emissions_agent_perspective: str
    emergency_agent_perspective: str
    consensus: str


@dataclass
class EmergencyCorridor:
    active: bool
    vehicle_type: str = ""
    estimated_time_saved_s: int = 0
    vehicles_affected: int = 0
    route: List[str] = field(default_factory=list)


@dataclass
class MissionFeedback:
    mission_id: str
    expected_delay_reduction: float
    actual_delay_reduction: float
    difference: float
    mission_success: bool


@dataclass
class CityMission:
    """The absolute final payload for a Smart City Operating System."""
    metadata: MissionMetadata
    mission_brief: str
    execution_plan: List[ExecutionStep]
    rollback_plan: RollbackPlan
    timeline: List[TimelineEvent]
    digital_twin: DigitalTwinState
    expected_impact: ImpactEstimate
    reasoning_tree: List[ReasoningNode]
    multi_agent_summary: MultiAgentSummary
    alternative_plans: List[AlternativePlan]
    emergency_corridor: EmergencyCorridor
    risk_assessment: RiskAssessment
    approval_required: bool

    def to_dict(self) -> dict:
        # Simplistic dictionary conversion for API consumption
        # A more robust Pydantic model would be used in the FastAPI layer
        return {
            "metadata": self.metadata.__dict__,
            "mission_brief": self.mission_brief,
            "execution_plan": [e.__dict__ for e in self.execution_plan],
            "rollback_plan": self.rollback_plan.__dict__,
            "timeline": [t.__dict__ for t in self.timeline],
            "digital_twin": {
                "current_state": [n.__dict__ for n in self.digital_twin.current_state],
                "expected_state": [n.__dict__ for n in self.digital_twin.expected_state]
            },
            "expected_impact": self.expected_impact.__dict__,
            "reasoning_tree": [r.__dict__ for r in self.reasoning_tree],
            "multi_agent_summary": self.multi_agent_summary.__dict__,
            "alternative_plans": [
                {"plan_name": a.plan_name, "description": a.description, "expected_impact": a.expected_impact.__dict__}
                for a in self.alternative_plans
            ],
            "emergency_corridor": self.emergency_corridor.__dict__,
            "risk_assessment": self.risk_assessment.__dict__,
            "approval_required": self.approval_required
        }
