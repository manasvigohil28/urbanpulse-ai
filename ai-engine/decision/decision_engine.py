"""
UrbanPulse AI — AI Decision Engine Orchestrator
===============================================
Consumes OptimizedCitySignals, builds a complete CityMission.
"""
import uuid
import datetime

from shared.schemas.optimization import OptimizedCitySignals, ImpactEstimate
from shared.schemas.decision import (
    CityMission, MissionMetadata, MissionStatus, MissionType
)

from decision.priority_engine import PriorityEngine
from decision.emergency_response import EmergencyResponseEngine
from decision.approval_engine import ApprovalEngine
from decision.execution_planner import RecommendationEngine, ExecutionPlanner
from decision.risk_assessment import AlternativePlanGenerator, RiskAssessor
from decision.reasoning_tree import ReasoningTreeGenerator, MultiAgentSummaryGenerator
from decision.mission_brief import MissionBriefGenerator, TimelineGenerator, RollbackEngine
from decision.digital_twin import DigitalTwinGenerator

class DecisionEngine:
    def __init__(self):
        self.priority = PriorityEngine()
        self.emergency = EmergencyResponseEngine()
        self.approval = ApprovalEngine()
        self.recommender = RecommendationEngine()
        self.planner = ExecutionPlanner()
        self.alt_plans = AlternativePlanGenerator()
        self.risk = RiskAssessor()
        self.reasoning = ReasoningTreeGenerator()
        self.multi_agent = MultiAgentSummaryGenerator()
        self.brief = MissionBriefGenerator()
        self.timeline = TimelineGenerator()
        self.rollback = RollbackEngine()
        self.twin = DigitalTwinGenerator()

    def process(self, signals: OptimizedCitySignals) -> CityMission:
        now_str = datetime.datetime.now().isoformat()
        
        # 1. Scoring & Emergency
        score, level = self.priority.score(signals)
        emergency = self.emergency.evaluate(signals)
        
        m_type = MissionType.EMERGENCY_CORRIDOR if emergency.active else MissionType.CONGESTION_RELIEF
        if score < 40 and not emergency.active: m_type = MissionType.ROUTINE_OPTIMIZATION
        
        # 2. Approvals
        needs_approval = self.approval.requires_approval(level, emergency)
        status = MissionStatus.PENDING_APPROVAL if needs_approval else MissionStatus.READY
        
        meta = MissionMetadata(
            mission_id=f"MISSION-{str(uuid.uuid4())[:8].upper()}",
            priority_score=score,
            priority_level=level,
            status=status,
            mission_type=m_type,
            generated_at=now_str,
            expires_at=(datetime.datetime.now() + datetime.timedelta(minutes=15)).isoformat()
        )
        
        # 3. Recommendations & Execution
        recs = self.recommender.generate(signals)
        exec_plan = self.planner.plan(recs)
        
        # 4. Impact & Alternatives
        overall_impact = ImpactEstimate(
            signals.summary.expected_city_delay_reduction,
            signals.summary.expected_city_delay_reduction * 1.1, # mock queue red
            signals.summary.expected_city_co2_reduction * 0.9, # fuel
            signals.summary.expected_city_co2_reduction,
            signals.summary.expected_city_delay_reduction * 0.8  # speed
        )
        alts = self.alt_plans.generate(signals)
        risk = self.risk.assess(signals)
        
        # 5. XAI
        tree = self.reasoning.generate(signals, emergency)
        multi = self.multi_agent.generate(signals, emergency)
        
        # 6. Briefs & Rollback
        brief = self.brief.generate(signals, recs, emergency)
        t_line = self.timeline.generate()
        rb = self.rollback.generate(signals)
        
        # 7. Twin
        dt = self.twin.generate(signals)
        
        return CityMission(
            metadata=meta,
            mission_brief=brief,
            execution_plan=exec_plan,
            rollback_plan=rb,
            timeline=t_line,
            digital_twin=dt,
            expected_impact=overall_impact,
            reasoning_tree=tree,
            multi_agent_summary=multi,
            alternative_plans=alts,
            emergency_corridor=emergency,
            risk_assessment=risk,
            approval_required=needs_approval
        )
