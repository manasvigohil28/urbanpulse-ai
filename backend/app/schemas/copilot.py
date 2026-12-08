# =============================================
# SCHEMAS: copilot.py
# AI Copilot Engine schemas.
# ChatMessage shape is ready for LLM streaming in future phases.
# =============================================

from __future__ import annotations

from typing import List, Optional
from pydantic import BaseModel, Field

from app.schemas.common import AIDecisionTrace


class ChatMessage(BaseModel):
    """A single message in the copilot conversation."""
    id:        str
    role:      str   = Field(..., pattern="^(user|assistant|system)$")
    content:   str
    timestamp: str
    confidence: Optional[float] = Field(None, ge=0.0, le=1.0)
    decision_trace: Optional[AIDecisionTrace] = None


class CopilotChatRequest(BaseModel):
    """Request body for POST /copilot."""
    message: str = Field(..., min_length=1, max_length=2000)
    history: List[ChatMessage] = []
    context: Optional[dict] = None   # Future: attach sensor context


class MissionBrief(BaseModel):
    """AI-generated shift briefing delivered at session start."""
    watch_zones:      List[str]
    priority_action:  str
    action_deadline:  str
    generated_at:     str
    confidence:       float
    decision_trace:   AIDecisionTrace


class CopilotResponse(BaseModel):
    """Full copilot page payload."""
    history:       List[ChatMessage]
    mission_brief: MissionBrief
