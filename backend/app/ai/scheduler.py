import asyncio
import logging
import time
from typing import Dict, Any

from app.ai.pipeline import PipelineManager
from app.ai.camera_manager import AsyncCameraManager
from app.ai.context import AIContext
from app.ai.metrics import MetricsTracker
from app.ai.status import RuntimeStatus
from app.ai.events import bus

logger = logging.getLogger("Scheduler")

class AIScheduler:
    def __init__(
        self,
        config: Dict[str, Any],
        camera_manager: AsyncCameraManager,
        pipeline: PipelineManager,
        metrics_tracker: MetricsTracker,
        health_monitor,
        recorder,
        state_manager,
        aggregator,
        pred_engine,
        opt_engine,
        decision_engine
    ):
        self.config = config
        self.interval = config.get("scheduler", {}).get("interval_seconds", 1.0)
        self.camera_manager = camera_manager
        self.pipeline = pipeline
        self.metrics_tracker = metrics_tracker
        self.health_monitor = health_monitor
        self.recorder = recorder
        
        self.state_manager = state_manager
        self.aggregator = aggregator
        self.pred_engine = pred_engine
        self.opt_engine = opt_engine
        self.decision_engine = decision_engine
        
        self._running = False
        self._task = None

    async def _loop(self):
        self.health_monitor.set_status(RuntimeStatus.RUNNING)
        logger.info(f"Started AI Scheduler loop with interval {self.interval}s")
        
        # State placeholders to enable fault isolation fallback
        cached_city_state = None
        cached_prediction = None
        cached_optimization = None
        cached_mission = None
        
        while self._running:
            start_time = time.time()
            timestamp_str = str(start_time)
            
            # Timing accumulators
            t_vision = 0.0
            t_understanding = 0.0
            t_prediction = 0.0
            t_optimization = 0.0
            t_decision = 0.0
            
            latest_detections = {}
            latest_observations = {}
            
            try:
                # ----------------------------------------------------
                # STEP 1 & 2: Vision & Understanding (Per Camera)
                # ----------------------------------------------------
                frames = self.camera_manager.get_frames()
                
                for cam_id, detection in frames.items():
                    if detection is None:
                        continue
                    
                    context = AIContext(camera_id=cam_id, detections=detection, timestamp=timestamp_str)
                    await self.pipeline.execute(context)
                    
                    t_vision += getattr(context.metrics, "vision_ms", 0.0)
                    t_understanding += getattr(context.metrics, "understanding_ms", 0.0)
                    
                    latest_detections[cam_id] = detection
                    if context.observation:
                        latest_observations[cam_id] = context.observation
                        # Feed into aggregator (Step 3 partial)
                        self.aggregator.update(cam_id, context.observation, context.observation.processing_stats)

                # ----------------------------------------------------
                # STEP 3: Aggregate CityState
                # ----------------------------------------------------
                try:
                    city_state = self.aggregator.emit()
                    if city_state:
                        cached_city_state = city_state
                    else:
                        city_state = cached_city_state
                except Exception as e:
                    logger.error(f"Aggregator Error: {e}")
                    city_state = cached_city_state
                    
                if not city_state:
                    # Nothing to predict/optimize yet
                    pass
                else:
                    # ----------------------------------------------------
                    # STEP 4: Prediction (City-Wide)
                    # ----------------------------------------------------
                    pred_start = time.perf_counter()
                    try:
                        prediction = self.pred_engine.process(city_state)
                        cached_prediction = prediction
                    except Exception as e:
                        logger.error(f"Prediction Engine Error: {e}")
                        prediction = cached_prediction
                    t_prediction = (time.perf_counter() - pred_start) * 1000.0

                    # ----------------------------------------------------
                    # STEP 5: Optimization (City-Wide)
                    # ----------------------------------------------------
                    opt_start = time.perf_counter()
                    try:
                        optimization = self.opt_engine.process(prediction)
                        cached_optimization = optimization
                    except Exception as e:
                        logger.error(f"Optimization Engine Error: {e}")
                        optimization = cached_optimization
                    t_optimization = (time.perf_counter() - opt_start) * 1000.0

                    # ----------------------------------------------------
                    # STEP 6: Decision (City-Wide)
                    # ----------------------------------------------------
                    dec_start = time.perf_counter()
                    try:
                        mission = self.decision_engine.process(optimization)
                        cached_mission = mission
                    except Exception as e:
                        logger.error(f"Decision Engine Error: {e}")
                        mission = cached_mission
                    t_decision = (time.perf_counter() - dec_start) * 1000.0

                # ----------------------------------------------------
                # STEP 7: Update StateManager
                # ----------------------------------------------------
                total_latency = (time.time() - start_time) * 1000.0
                
                self.state_manager.update_cycle(
                    timestamp=timestamp_str,
                    latency=total_latency,
                    camera_count=len(frames),
                    city_state=cached_city_state,
                    prediction=cached_prediction,
                    optimization=cached_optimization,
                    mission=cached_mission,
                    detections=latest_detections,
                    observations=latest_observations
                )
                
                self.metrics_tracker.record_frame(total_latency)

                # ----------------------------------------------------
                # STEP 8: Publish Events
                # ----------------------------------------------------
                bus.publish("CityCycleCompleted", self.state_manager.get_cycle_metadata())
                if cached_mission and getattr(cached_mission, "active_missions", None):
                    bus.publish("CityMissionUpdated", cached_mission)

            except Exception as e:
                logger.error(f"Scheduler core loop error: {e}")
                self.health_monitor.set_status(RuntimeStatus.RECOVERING, str(e))
            
            elapsed = time.time() - start_time
            sleep_time = max(0, self.interval - elapsed)
            await asyncio.sleep(sleep_time)

    def start(self):
        if not self._running:
            self._running = True
            self._task = asyncio.create_task(self._loop())

    def stop(self):
        self._running = False
        self.health_monitor.set_status(RuntimeStatus.PAUSED)
        if self._task:
            self._task.cancel()
