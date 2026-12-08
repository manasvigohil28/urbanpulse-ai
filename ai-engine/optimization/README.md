# Signal Optimization Engine (Phase 5)

The Decision-Making AI Engine for UrbanPulse AI.

## Architecture

This module consumes `PredictedCityState` (produced by the Phase 4 Prediction Engine) and outputs an `OptimizedCitySignals` plan.

Unlike prediction, optimization requires interacting with physical reality. Thus, this engine enforces strict physical intersection constraints (minimum green times, maximum cycles, etc.) via the `IntersectionModel`.

### Pipeline Flow

`PredictedCityState` -> `Traffic Pressure` -> `Phase Optimizer` -> `Green Time Allocator` -> `Coordination Engine` -> `Impact Estimator` -> `Optimization Summary`

### Extensibility (ML Integration)

Currently, the engine uses heuristics to determine traffic pressure and optimal phase ratios.
These modules (`TrafficPressureEngine`, `SignalPhaseOptimizer`) are designed behind clean interfaces. They can be replaced in the future by deep reinforcement learning (RL) agents without disrupting the pipeline.

## Features

- **Traffic Pressure Engine:** Scales prioritization based on density, queue lengths, future risk, and emergency vehicles.
- **Strict Constraints:** Outputs will never recommend unsafe timings (e.g., green times below 15s).
- **Green Wave Coordination:** Automatically synchronizes consecutive intersections if they are both experiencing high pressure, allowing continuous traffic flow.
- **Quantifiable Impact:** Estimates exact percentages of CO2, fuel, and delay saved by switching to the optimized plan.

## Testing

Run the isolated synthetic test to see the engine optimize traffic and build a green wave:

```bash
python test_optimizer.py
```
