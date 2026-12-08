# =============================================
# ENGINE: copilot_service.py
# AI Copilot Engine — pulls brief from live AI Engine.
# =============================================

from datetime import datetime, timezone

from app.core.logging import get_logger, log_engine_call
from app.schemas.common import AIDecisionTrace, ExpectedImpact
from app.schemas.copilot import (
    ChatMessage, CopilotChatRequest, CopilotResponse,
    MissionBrief,
)
from app.ai import get_engine

logger = get_logger("CopilotEngine")

# The copilot answers from live pipeline state using keyword routing. It is NOT
# a language model -- there is no LLM anywhere in this project. It looks up real
# numbers and reports them, and says so plainly when a question falls outside
# what it can look up.
#
# The previous implementation picked a random canned paragraph and filled it with
# invented statistics ("density 23% above threshold", "34% spare capacity") for
# any question at all, with a confidence score attached. Every figure below is
# read from the running engine instead.

# Newline, for composing the markdown bodies below.
NL = chr(10)

ENGINE_KIND = "rule-based"
ENGINE_NOTE = "Rule-based lookup over live pipeline state. Not a language model."


def _observations():
    """cam_id -> observation, from the most recent completed cycle."""
    return (get_engine().state.latest_observations or {})


def _fmt_junction(cam_id, obs) -> str:
    return (f"- **{cam_id}** - {obs.vehicle_count} vehicles, "
            f"{obs.average_speed:.1f} km/h, queue {obs.queue_length:.0f} veh, "
            f"density {obs.lane_density:.0f}%")


def _answer_congestion(obs_map):
    if not obs_map:
        return None, []
    ranked = sorted(obs_map.items(), key=lambda kv: kv[1].lane_density, reverse=True)
    worst_id, worst = ranked[0]
    lines = [_fmt_junction(cid, o) for cid, o in ranked]
    body = (f"**{worst_id}** is the most congested junction right now at "
            f"{worst.lane_density:.0f}% lane density and {worst.average_speed:.1f} km/h."
            + NL + NL + "All monitored junctions:" + NL + NL.join([""] + lines))
    return body, [f"Ranked {len(ranked)} junctions by live lane density",
                  f"Highest: {worst_id} at {worst.lane_density:.0f}%",
                  f"Lowest: {ranked[-1][0]} at {ranked[-1][1].lane_density:.0f}%"]


def _answer_speed(obs_map):
    if not obs_map:
        return None, []
    speeds = [(c, o.average_speed) for c, o in obs_map.items()]
    avg = sum(v for _, v in speeds) / len(speeds)
    slowest = min(speeds, key=lambda kv: kv[1])
    body = (f"City-wide average speed is **{avg:.1f} km/h** across "
            f"{len(speeds)} junctions. Slowest is **{slowest[0]}** at "
            f"{slowest[1]:.1f} km/h." + NL + NL
            + NL.join(f"- {c}: {v:.1f} km/h" for c, v in sorted(speeds, key=lambda kv: kv[1])))
    return body, [f"Mean of {len(speeds)} per-junction speed estimates",
                  f"Slowest: {slowest[0]} at {slowest[1]:.1f} km/h"]


def _answer_queue(obs_map):
    if not obs_map:
        return None, []
    queues = sorted(((c, o.queue_length) for c, o in obs_map.items()),
                    key=lambda kv: kv[1], reverse=True)
    total = sum(v for _, v in queues)
    body = (f"**{total:.0f} vehicles** are queued across the network." + NL + NL
            + NL.join(f"- {c}: {v:.0f} queued" for c, v in queues))
    return body, [f"Summed queue estimates from {len(queues)} junctions",
                  f"Longest: {queues[0][0]} at {queues[0][1]:.0f} vehicles"]


def _answer_vehicles(obs_map):
    if not obs_map:
        return None, []
    total = sum(o.vehicle_count for o in obs_map.values())
    mix = {}
    for o in obs_map.values():
        for k, n in (("cars", o.cars), ("trucks", o.trucks),
                     ("buses", o.buses), ("motorcycles", o.bikes)):
            mix[k] = mix.get(k, 0) + n
    present = NL.join(f"- {k}: {v}" for k, v in mix.items() if v)
    body = (f"**{total} vehicles** currently tracked across "
            f"{len(obs_map)} cameras." + NL + NL + (present or "- no class breakdown available"))
    return body, [f"Summed detections from {len(obs_map)} active cameras",
                  "Counts are per-frame YOLO11n detections, not unique vehicles"]


def _answer_incidents(obs_map):
    flagged = [(c, list(o.incidents or [])) for c, o in obs_map.items() if o.incidents]
    if not flagged:
        return ("No incidents flagged at any monitored junction in the latest cycle.",
                [f"Checked {len(obs_map)} junctions", "Incident detector returned no flags"])
    lines = NL.join(f"- **{c}**: {', '.join(i)}" for c, i in flagged)
    return (f"**{len(flagged)}** junction(s) with flagged incidents:" + NL + NL + lines,
            [f"{len(flagged)} of {len(obs_map)} junctions flagged",
             "Rule-based incident detector (stopped vehicle, wrong direction)"])


def _answer_signals():
    """Report the optimizer's recommended plan per intersection.

    optimized_signal_plan is a SignalPlan object with named per-approach green
    times, not a sequence -- an earlier version here sliced it like a list and
    returned a 500.
    """
    opt = get_engine().state.latest_optimization
    intersections = list(getattr(opt, "intersections", None) or [])
    if not intersections:
        return None, []

    lines = []
    for i in intersections[:6]:
        plan = getattr(i, "optimized_signal_plan", None)
        if plan is None:
            continue
        greens = ", ".join(
            f"{d} {getattr(plan, d + '_green', 0)}s"
            for d in ("north", "south", "east", "west")
        )
        lines.append(f"- **{i.intersection}** (priority {i.priority}): {greens}")

    if not lines:
        return None, []

    return ("Optimizer recommendations for this cycle:" + NL + NL + NL.join(lines),
            [f"{len(intersections)} intersections optimized in the latest cycle",
             "Green times are recommendations; no signal hardware is driven"])


def _answer_status(obs_map):
    cs = get_engine().state.latest_city_state
    meta = get_engine().state.get_cycle_metadata() or {}
    bits = [f"- Cameras online: {len(obs_map)}"]
    if cs is not None:
        bits += [f"- Vehicles tracked: {getattr(cs, 'total_vehicles', 'n/a')}",
                 f"- Average city speed: {getattr(cs, 'average_city_speed_kmh', 0):.1f} km/h",
                 f"- City health score: {getattr(cs, 'city_health_score', 'n/a')}",
                 f"- Critical junctions: {len(getattr(cs, 'critical_intersections', []) or [])}"]
    if meta.get("cycle_id") is not None:
        bits.append(f"- Pipeline cycle: {meta['cycle_id']}")
    return ("System status:" + NL + NL + NL.join(bits),
            ["Read directly from the latest completed pipeline cycle"])


# Keyword -> handler. First match wins, so order matters.
_ROUTES = [
    (("congest", "busy", "worst", "jam", "density", "traffic now"), "congestion"),
    (("speed", "fast", "slow", "km/h", "kmh"), "speed"),
    (("queue", "backlog", "waiting", "stopped line"), "queue"),
    (("how many", "vehicle", "count", "car", "truck", "bus", "bike"), "vehicles"),
    (("incident", "accident", "anomaly", "alert", "wrong direction"), "incidents"),
    (("signal", "timing", "green", "phase", "optimi"), "signals"),
    (("status", "health", "system", "online", "summary", "overview"), "status"),
]

_CAPABILITIES = (
    "I answer from the live pipeline, so I can only report what it measures. "
    "Try asking about:" + NL + NL
    + "- which junction is most congested" + NL
    + "- current speeds or queue lengths" + NL
    + "- how many vehicles are being tracked" + NL
    + "- any flagged incidents" + NL
    + "- current signal timing recommendations" + NL
    + "- overall system status"
)



def _real_impact(mission) -> ExpectedImpact:
    """Expected impact from the mission itself, or n/a. Never invented."""
    imp = getattr(mission, "expected_impact", None)
    if imp is None:
        return ExpectedImpact(delay_reduction="n/a")
    try:
        return ExpectedImpact(
            delay_reduction=f"-{imp.delay_reduction_percent:.0f}%",
            co2_saved=f"-{imp.co2_reduction_percent:.0f}%",
        )
    except AttributeError:
        return ExpectedImpact(delay_reduction="n/a")


def _real_confidence(mission) -> float:
    c = getattr(getattr(mission, "metadata", None), "confidence", None)
    return round(float(c), 2) if isinstance(c, (int, float)) else 0.0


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
                timestamp=now, confidence=_real_confidence(m),
                decision_trace=AIDecisionTrace(
                    recommendation="Action recommended",
                    confidence=_real_confidence(m),
                    reasoning=[r.logic for r in m.reasoning_tree] if hasattr(m, "reasoning_tree") else [],
                    expected_impact=_real_impact(m),
                ),
            )
        ]

        mission_brief = MissionBrief(
            watch_zones=[m.execution_plan[0].target_intersection] if hasattr(m, "execution_plan") and m.execution_plan else ["Global Zone"],
            priority_action=m.execution_plan[0].action if m.execution_plan else "Optimize flow",
            action_deadline="ASAP",
            generated_at=now,
            confidence=_real_confidence(m),
            decision_trace=AIDecisionTrace(
                recommendation=m.execution_plan[0].action if m.execution_plan else "",
                confidence=_real_confidence(m),
                reasoning=[r.logic for r in m.reasoning_tree] if hasattr(m, "reasoning_tree") else [],
                expected_impact=_real_impact(m),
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
        """Route the question to a live-state lookup.

        No model is involved. If nothing matches, say so rather than
        inventing an answer -- an honest "I cannot answer that" is worth
        more in front of an operator than a fluent guess.
        """
        logger.info(f"-> Query: {request.message[:60]}")
        q = request.message.lower().strip()
        obs_map = _observations()

        handler = None
        for keywords, name in _ROUTES:
            if any(k in q for k in keywords):
                handler = name
                break

        body, reasoning = None, []
        if handler == "congestion":
            body, reasoning = _answer_congestion(obs_map)
        elif handler == "speed":
            body, reasoning = _answer_speed(obs_map)
        elif handler == "queue":
            body, reasoning = _answer_queue(obs_map)
        elif handler == "vehicles":
            body, reasoning = _answer_vehicles(obs_map)
        elif handler == "incidents":
            body, reasoning = _answer_incidents(obs_map)
        elif handler == "signals":
            body, reasoning = _answer_signals()
        elif handler == "status":
            body, reasoning = _answer_status(obs_map)

        if body is None:
            if handler and not obs_map:
                body = ("The AI pipeline has not completed a cycle yet, so I have no "
                        "measurements to report. Give it a few seconds and ask again.")
                reasoning = ["No observations in state yet"]
                confidence = 0.0
            else:
                body = ("I cannot answer that from the data this system collects." + NL + NL
                        + _CAPABILITIES)
                reasoning = ["No handler matched the question",
                             "This copilot performs lookups only; it does not generate text"]
                confidence = 0.0
        else:
            # Confidence is the mean detector confidence behind the numbers quoted,
            # not a rhetorical flourish. With no observations backing it, it is 0.
            confs = [o.confidence for o in obs_map.values()] if obs_map else []
            confidence = round(sum(confs) / len(confs), 2) if confs else 0.0

        content = body + NL + NL + f"*{ENGINE_NOTE}*"

        return ChatMessage(
            id=f"msg-{int(datetime.now().timestamp() * 1000)}",
            role="assistant",
            content=content,
            timestamp=datetime.now(timezone.utc).isoformat(),
            confidence=confidence,
            decision_trace=AIDecisionTrace(
                recommendation=(body.splitlines()[0][:120] if body else ""),
                confidence=confidence,
                reasoning=reasoning,
                expected_impact=ExpectedImpact(delay_reduction="n/a"),
            ),
        )


copilot_engine = CopilotEngine()
