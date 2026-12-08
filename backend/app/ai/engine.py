import asyncio
import logging
import yaml
import sys
from pathlib import Path
from typing import Dict, Any

# Ensure ai-engine is in the path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent / "ai-engine"))

from understanding.observation_engine import ObservationEngine
from understanding.city_state_aggregator import CityStateAggregator
from prediction.prediction_engine import PredictionEngine
from optimization.optimization_engine import OptimizationEngine
from decision.decision_engine import DecisionEngine

from app.ai.camera_manager import AsyncCameraManager
from app.ai.pipeline import PipelineManager
from app.ai.scheduler import AIScheduler
from app.ai.metrics import MetricsTracker
from app.ai.health import HealthMonitor
from app.ai.state import StateManager
from app.ai.recorder import PipelineRecorder
from app.ai.events import bus
from app.ai.status import RuntimeStatus

logger = logging.getLogger("AIEngineManager")

class AIEngineManager:
    _instance = None
    
    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(AIEngineManager, cls).__new__(cls, *args, **kwargs)
        return cls._instance

    def __init__(self):
        if hasattr(self, '_initialized') and self._initialized:
            return
            
        self.state = StateManager()
        self.metrics = MetricsTracker()
        self.health = HealthMonitor(self.metrics)
        self.recorder = PipelineRecorder()
        
        # PipelineManager handles ONLY per-camera Vision + Understanding
        self.pipeline = PipelineManager()
        
        self.camera_manager = None
        self.scheduler = None
        self.config = {}

        # AI Engines
        self.obs_engines: Dict[str, ObservationEngine] = {}
        self.aggregator = None
        self.pred_engine = None
        self.opt_engine = None
        self.decision_engine = None
        
        self._initialized = True

    def load_config(self, env: str = "development"):
        config_path = Path(__file__).parent.parent / f"config/{env}.yaml"
        if not config_path.exists():
            logger.warning(f"Config {env}.yaml not found. Using defaults.")
            self.config = {"scheduler": {"interval_seconds": 1.0}}
        else:
            with open(config_path, "r") as f:
                self.config = yaml.safe_load(f)
                
    def setup_pipeline_stages(self):
        self.pipeline.register(self._stage_vision)
        self.pipeline.register(self._stage_understanding)

    def _stage_vision(self, context):
        # Detections are already extracted by camera_manager.get_frames() and placed in context
        pass

    def _stage_understanding(self, context):
        if context.camera_id in self.obs_engines and context.detections:
            obs = self.obs_engines[context.camera_id].push_frame(context.detections)
            if obs:
                context.observation = obs

    async def startup(self, env: str = "development"):
        self.health.set_status(RuntimeStatus.LOADING)
        logger.info("--- AI Engine Lifecycle: STARTUP ---")
        
        logger.info("1. Load Config")
        self.load_config(env)
        
        logger.info("2. Initialize Camera Manager & Load YOLO")
        self.camera_manager = AsyncCameraManager(self.config.get("ai", {}))
        try:
            await self.camera_manager.initialize()
        except Exception as e:
            logger.error(f"Failed to initialize cameras: {e}")
            self.health.set_status(RuntimeStatus.ERROR, str(e))
            return

        logger.info("3. Instantiate AI Engines")
        engine_configs = self.camera_manager._engine_manager.configs
        for cam_id, cfg in engine_configs.items():
            self.obs_engines[cam_id] = ObservationEngine(intersection_config=cfg, window_size=30)
            
        self.aggregator = CityStateAggregator(list(engine_configs.values()))
        self.pred_engine = PredictionEngine()
        self.opt_engine = OptimizationEngine()
        self.decision_engine = DecisionEngine()
            
        logger.info("4. Setup Pipeline Registry")
        self.setup_pipeline_stages()
        
        logger.info("5. Start Scheduler")
        self.scheduler = AIScheduler(
            config=self.config,
            camera_manager=self.camera_manager,
            pipeline=self.pipeline,
            metrics_tracker=self.metrics,
            health_monitor=self.health,
            recorder=self.recorder,
            state_manager=self.state,
            aggregator=self.aggregator,
            pred_engine=self.pred_engine,
            opt_engine=self.opt_engine,
            decision_engine=self.decision_engine
        )
        self.scheduler.start()
        
        logger.info("AI Engine Ready.")

    async def shutdown(self):
        logger.info("--- AI Engine Lifecycle: SHUTDOWN ---")
        if self.scheduler:
            self.scheduler.stop()
        if self.camera_manager:
            await self.camera_manager.release_all()
        self.health.set_status(RuntimeStatus.PAUSED)
