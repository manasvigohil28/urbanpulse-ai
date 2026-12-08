from app.ai.context import AIContext
from typing import Dict, Any

def serialize_dashboard(context: AIContext) -> Dict[str, Any]:
    if not context or not context.mission:
        return {}
    m = context.mission
    if hasattr(m, "to_dict"):
        return m.to_dict()
    return m

def serialize_prediction(context: AIContext) -> Dict[str, Any]:
    if not context or not context.prediction:
        return {}
    p = context.prediction
    if hasattr(p, "to_dict"):
        return p.to_dict()
    return p

def serialize_optimization(context: AIContext) -> Dict[str, Any]:
    if not context or not context.optimization:
        return {}
    o = context.optimization
    if hasattr(o, "to_dict"):
        return o.to_dict()
    return o

def serialize_copilot(context: AIContext) -> Dict[str, Any]:
    if not context or not context.mission:
        return {}
    m = context.mission
    return {
        "mission_brief": getattr(m, "mission_brief", ""),
        "reasoning_tree": [r.__dict__ for r in getattr(m, "reasoning_tree", [])] if hasattr(m, "reasoning_tree") else [],
        "multi_agent_summary": getattr(m, "multi_agent_summary", {}).__dict__ if hasattr(getattr(m, "multi_agent_summary", {}), "__dict__") else getattr(m, "multi_agent_summary", {}),
        "alternative_plans": [a.__dict__ for a in getattr(m, "alternative_plans", [])] if hasattr(m, "alternative_plans") else []
    }
