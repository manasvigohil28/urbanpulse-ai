# Prediction Engine (Phase 4)

The Predictive Traffic Intelligence Engine for UrbanPulse AI.

## Architecture

This module consumes `CityState` (produced by the Observation Engine) and outputs a `PredictedCityState` that contains rich, explainable forecasts for every intersection.

The engine uses a highly modular architecture where heuristic modules can be seamlessly replaced by Machine Learning models.

### Pipeline Flow

`ObservationResult` -> `FeatureBuilder` -> `Predictor Modules` -> `Confidence Engine` -> `Reasoning Engine` (XAI) -> `Summary Generator`

### Extensibility (ML Integration)

Currently, the engine uses rule-based heuristics to forecast speed, queue, and density growth.
Because each predictor implements a uniform interface, replacing the `CongestionPredictor` with an `XGBoostPredictor` requires exactly **zero** changes to the frontend, backend, or Vision engine.

## Features

- **Multi-Horizon Forecasting:** Predicts traffic states 5, 10, and 15 minutes into the future.
- **Explainable AI (XAI):** Uses a `ReasoningEngine` to output `feature_importance`, revealing *why* the prediction was made.
- **Decision Support:** Provides a `RiskLevel`, `TrafficTrend`, and actionable `recommended_actions`.
- **Expected Improvements:** Anticipates how much traffic metrics (queue, delay, CO2) will improve if the recommended actions are taken (to be consumed by the Phase 5 Optimization Engine).
- **Executive Summaries:** Auto-generates a textual `CityPredictionSummary` for the dashboard (e.g., "3 intersections likely to become congested. Highest Risk: SG Highway").

## Testing

Run the isolated synthetic test to see the engine in action without requiring video feeds or YOLO inference:

```bash
python test_prediction.py
```
