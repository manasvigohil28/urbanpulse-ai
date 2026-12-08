import time
import logging
import asyncio
from typing import List, Any
from app.ai.context import AIContext
from app.ai.exceptions import VisionError, UnderstandingError, PredictionError, OptimizationError, DecisionError
from app.ai.events import bus

logger = logging.getLogger("PipelineManager")

class PipelineManager:
    def __init__(self):
        self._stages = []
        
    def register(self, stage_func):
        """Registers a pipeline stage function that takes an AIContext."""
        self._stages.append(stage_func)
        
    async def execute(self, context: AIContext) -> AIContext:
        start_total = time.perf_counter()
        
        try:
            for stage in self._stages:
                stage_start = time.perf_counter()
                
                # Execute stage
                stage_name = getattr(stage, "__name__", stage.__class__.__name__)
                
                try:
                    if asyncio.iscoroutinefunction(stage):
                        await stage(context)
                    else:
                        stage(context)
                except Exception as e:
                    logger.error(f"Stage {stage_name} failed: {e}")
                    raise e
                    
                stage_latency = (time.perf_counter() - stage_start) * 1000
                
                # Update metrics
                if "vision" in stage_name.lower():
                    context.metrics.vision_ms = stage_latency
                elif "understanding" in stage_name.lower():
                    context.metrics.understanding_ms = stage_latency
                    
            context.metrics.total_ms = (time.perf_counter() - start_total) * 1000
            
            # Emit per-camera events (if needed, but mostly handled by scheduler now)
            bus.publish("CameraPipelineCompleted", context)
                
        except Exception as e:
            logger.error(f"Pipeline execution failed: {e}")
            
        return context
