"""
UrbanPulse AI — Prediction Engine Orchestrator
==============================================
Consumes CityState, coordinates all prediction modules, and outputs PredictedCityState.
"""
import time
import datetime
from typing import Dict, List

from shared.schemas.observation import CityState
from shared.schemas.prediction import (
    PredictedCityState, PredictedIntersectionSnapshot, PredictionResult,
    PredictionWindow, PredictionMetadata, PredictionHorizon
)
from prediction.feature_builder import FeatureBuilder
from prediction.history_buffer import HistoryBuffer
from prediction.congestion_predictor import CongestionPredictor
from prediction.queue_predictor import QueuePredictor
from prediction.speed_predictor import SpeedPredictor
from prediction.travel_time_predictor import TravelTimePredictor
from prediction.confidence_engine import ConfidenceEngine
from prediction.reasoning_engine import ReasoningEngine
from prediction.prediction_summary import PredictionSummaryGenerator

class PredictionEngine:
    def __init__(self, history_length: int = 20):
        self.history = HistoryBuffer(max_length=history_length)
        self.feature_builder = FeatureBuilder()
        self.congestion_pred = CongestionPredictor()
        self.queue_pred = QueuePredictor()
        self.speed_pred = SpeedPredictor()
        self.travel_time_pred = TravelTimePredictor()
        self.confidence_engine = ConfidenceEngine()
        self.reasoning_engine = ReasoningEngine()
        self.summary_generator = PredictionSummaryGenerator()

    def process(self, city_state: CityState) -> PredictedCityState:
        t0 = time.perf_counter()
        predicted_snapshots: List[PredictedIntersectionSnapshot] = []

        now = datetime.datetime.now(datetime.timezone.utc)
        meta = PredictionMetadata()

        for snap in city_state.intersections:
            obs = snap.observation
            t_int_start = time.perf_counter()
            
            # Update history
            self.history.push(obs)
            
            features = self.feature_builder.build_features(obs)
            growth_rates = self.history.get_growth_rates(snap.name)
            trend = self.history.get_trend(snap.name)
            hist_len = len(self.history.get_history(snap.name))
            
            # Create windows for 5, 10, 15
            windows = {}
            for m in [5, 10, 15]:
                cong_res = self.congestion_pred.predict(features, growth_rates, m)
                q_res = self.queue_pred.predict(features, growth_rates, m)
                spd_res = self.speed_pred.predict(features, growth_rates, m)
                tt = self.travel_time_pred.predict(spd_res["future_speed_kmh"])
                
                windows[m] = PredictionWindow(
                    future_speed_kmh=spd_res["future_speed_kmh"],
                    future_density_percent=cong_res["future_density_percent"],
                    future_queue_length=q_res["future_queue_length"],
                    future_los=cong_res["future_los"],
                    travel_time_s=tt,
                    congestion_probability=cong_res["congestion_probability"],
                    severity=q_res["severity"],
                    risk_level=cong_res["risk_level"],
                    trend=trend
                )
                
            conf = self.confidence_engine.calculate(features, growth_rates, 15, hist_len)
            reasoning, recs, expected_imp = self.reasoning_engine.generate_reasoning(features, growth_rates, windows[15].risk_level)
            
            horizon = PredictionHorizon(
                generated_at=now.isoformat(),
                expires_at=(now + datetime.timedelta(minutes=15)).isoformat(),
                target_time_5min=(now + datetime.timedelta(minutes=5)).isoformat(),
                target_time_10min=(now + datetime.timedelta(minutes=10)).isoformat(),
                target_time_15min=(now + datetime.timedelta(minutes=15)).isoformat(),
            )
            
            t_int_end = time.perf_counter()
            
            pred_result = PredictionResult(
                intersection=snap.name,
                timestamp=now.isoformat(),
                metadata=meta,
                horizon=horizon,
                current_state_summary=f"LOS {obs.los}, Speed {obs.average_speed}km/h, Q {obs.queue_length}",
                prediction_5min=windows[5],
                prediction_10min=windows[10],
                prediction_15min=windows[15],
                confidence=conf,
                reasoning=reasoning,
                recommended_actions=recs,
                expected_improvement=expected_imp,
                processing_time_ms=round((t_int_end - t_int_start) * 1000.0, 2)
            )
            
            predicted_snapshots.append(PredictedIntersectionSnapshot(name=snap.name, observation=obs, prediction=pred_result))

        # Generate summary
        summary = self.summary_generator.generate(predicted_snapshots)
        
        return PredictedCityState(
            timestamp=now.isoformat(),
            city_health_score=city_state.city_health_score,
            total_vehicles=city_state.total_vehicles,
            average_city_speed_kmh=city_state.average_city_speed_kmh,
            city_prediction_summary=summary,
            intersections=predicted_snapshots
        )
