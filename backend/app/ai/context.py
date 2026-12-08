from dataclasses import dataclass, field
from typing import Dict, Any, Optional

@dataclass
class PipelineMetrics:
    vision_ms: float = 0.0
    understanding_ms: float = 0.0
    prediction_ms: float = 0.0
    optimization_ms: float = 0.0
    decision_ms: float = 0.0
    total_ms: float = 0.0

@dataclass
class VersionMetadata:
    pipeline_version: str = "1.0"
    vision_model: str = "YOLO11n"
    prediction_model: str = "Heuristic-v1"
    optimizer: str = "Pressure-v1"
    decision_engine: str = "Mission-v1"

@dataclass
class AIContext:
    camera_id: str
    frame: Any = None
    detections: Optional[Any] = None
    observation: Optional[Any] = None
    city_state: Optional[Any] = None
    prediction: Optional[Any] = None
    optimization: Optional[Any] = None
    mission: Optional[Any] = None
    
    timestamp: str = ""
    metrics: PipelineMetrics = field(default_factory=PipelineMetrics)
    version: VersionMetadata = field(default_factory=VersionMetadata)
