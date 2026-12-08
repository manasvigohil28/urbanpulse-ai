# AI Decision Execution & Digital Twin Engine (Phase 6)

The Mission Control layer for UrbanPulse AI.

## Architecture

This module consumes `OptimizedCitySignals` (produced by the Phase 5 Optimization Engine) and outputs a highly structured `CityMission`.

While Phase 5 generates raw numbers (e.g., Green Time = 42s), Phase 6 translates those numbers into a human-readable, executable, fail-safe "Mission." This represents the final layer before the data is presented to the dashboard and executed by physical hardware.

### Pipeline Flow

`OptimizedCitySignals` -> `Priority Engine` -> `Emergency Response Engine` -> `Approval Engine` -> `Recommendation Engine` -> `Execution Planner` -> `Risk Assessor` -> `Reasoning Tree` -> `Multi-Agent Summary` -> `Mission Brief` -> `Digital Twin` -> `CityMission`

### The "City Mission" Concept

Enterprise Smart City platforms do not blindly execute commands. They generate "Missions." 
A Mission contains:
- **Execution Plan:** Sequential step-by-step instructions.
- **Rollback Plan:** Failsafe triggers to revert changes if conditions worsen.
- **Alternative Plans:** Plan B and Plan C.
- **Risk Assessment:** Identified negative trade-offs.
- **Explainability (XAI):** A full Reasoning Tree and Multi-Agent Summary justifying the decision.

### Flagship Feature: AI Emergency Response System

The engine includes a dedicated Emergency Response module. If an ambulance (or fire/police/VIP) is detected by the Vision Engine, the Decision Engine automatically hijacks routine traffic logic. 
It charts an emergency route, creates an immediate Green Wave, suspends human-approval requirements (auto-executes), and quantifies the exact time saved for the emergency vehicle.

## Testing

Run the isolated synthetic test to simulate an ambulance triggering a City Mission:

```bash
python test_decision.py
```
