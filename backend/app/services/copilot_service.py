# =============================================
# ENGINE: copilot_service.py
# AI Copilot Engine — pulls brief from live AI Engine.
# =============================================

import random
from datetime import datetime, timezone

from app.core.logging import get_logger, log_engine_call
from app.schemas.common import AIDecisionTrace, ExpectedImpact
from app.schemas.copilot import (
    ChatMessage, CopilotChatRequest, CopilotResponse,
    MissionBrief,
)
from app.ai import get_engine

logger = get_logger("CopilotEngine")

_DEMO_RESPONSES = [
    {
        "content": "Based on current sensor data, **{query}** shows elevated congestion. "
                   "AI recommends adjusting signal timing on parallel corridors to absorb overflow.",
        "reasoning": [
            "Sensor data shows vehicle density 23% above threshold",
            "Parallel corridor has 34% spare capacity",
            "Signal adjustment resolved similar pattern on 8 previous occasions",
        ],
        "impact": {"delay_reduction": "-18%", "co2_saved": "-12%"},
    }
]


class CopilotEngine:
    @log_engine_call(logger, "get_history")
    def get_history(self) -> CopilotResponse:
        engine = get_engine()
        m = engine.state.latest_mission
        
        active_mission = None
        if m and hasattr(m, "active_missions") and m.active_missions:
            first_key = list(m.active_missions.keys())[0]
            active_mission = m.active_missions[first_key]
        elif m and hasattr(m, "metadata"):
            active_mission = m
        
        now = datetime.now(timezone.utc).isoformat()
        
        if not active_mission:
            return self._get_fallback_history(now)
            
        m = active_mission
        
        history = [
            ChatMessage(
                id="msg-001", role="assistant",
                content=f"Mission Brief: {m.mission_brief}",
                timestamp=now, confidence=0.95,
                decision_trace=AIDecisionTrace(
                    recommendation="Action recommended",
                    confidence=0.95,
                    reasoning=[r.logic for r in m.reasoning_tree] if hasattr(m, "reasoning_tree") else [],
                    expected_impact=ExpectedImpact(delay_reduction="-18%", co2_saved="-11%"),
                ),
            )
        ]

        mission_brief = MissionBrief(
            watch_zones=[m.execution_plan[0].target_intersection] if hasattr(m, "execution_plan") and m.execution_plan else ["Global Zone"],
            priority_action=m.execution_plan[0].action if m.execution_plan else "Optimize flow",
            action_deadline="ASAP",
            generated_at=now,
            confidence=0.95,
            decision_trace=AIDecisionTrace(
                recommendation=m.execution_plan[0].action if m.execution_plan else "",
                confidence=0.95,
                reasoning=[r.logic for r in m.reasoning_tree] if hasattr(m, "reasoning_tree") else [],
                expected_impact=ExpectedImpact(
                    delay_reduction="-20%", co2_saved="-10%",
                    vehicles_affected=100, resolution_eta_minutes=5,
                ),
            ),
        )

        return CopilotResponse(history=history, mission_brief=mission_brief)

    def _get_fallback_history(self, now: str) -> CopilotResponse:
        history = [
            ChatMessage(
                id="msg-loading", role="assistant",
                content="I am waiting for the AI Engine to generate the first mission brief...",
                timestamp=now, confidence=0.0,
                decision_trace=AIDecisionTrace(
                    recommendation="Wait", confidence=0.0, reasoning=[],
                    expected_impact=ExpectedImpact(delay_reduction="0%")
                )
            )
        ]
        mission_brief = MissionBrief(
            watch_zones=["Initializing..."],
            priority_action="Wait for AI Pipeline",
            action_deadline="N/A",
            generated_at=now,
            confidence=0.0,
            decision_trace=AIDecisionTrace(
                recommendation="Wait", confidence=0.0, reasoning=[],
                expected_impact=ExpectedImpact(delay_reduction="0%")
            )
        )
        return CopilotResponse(history=history, mission_brief=mission_brief)

    @log_engine_call(logger, "send_message")
    def send_message(self, request: CopilotChatRequest) -> ChatMessage:
        logger.info(f"→ Processing query: {request.message[:60]}...")
        template = random.choice(_DEMO_RESPONSES)
        content = template["content"].replace("{query}", request.message[:40])
        confidence = round(0.85 + random.random() * 0.12, 2)

        return ChatMessage(
            id=f"msg-{int(datetime.now().timestamp())}",
            role="assistant",
            content=content,
            timestamp=datetime.now(timezone.utc).isoformat(),
            confidence=confidence,
            decision_trace=AIDecisionTrace(
                recommendation=content[:80] + "...",
                confidence=confidence,
                reasoning=template["reasoning"],
                expected_impact=ExpectedImpact(**template.get("impact", {})),
            ),
        )

copilot_engine = CopilotEngine()
