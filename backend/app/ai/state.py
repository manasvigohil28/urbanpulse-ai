import collections
from typing import Dict, Any, List

class StateManager:
    def __init__(self, historical_size: int = 20):
        # Metadata
        self.cycle_id: int = 0
        self.timestamp: str = ""
        self.pipeline_latency: float = 0.0
        self.camera_count: int = 0
        self.pipeline_version: str = "1.0.0"
        self.schema_version: str = "v3"

        # City-wide state objects (populated by Scheduler exactly once per cycle)
        self.latest_city_state: Any = None
        self.latest_prediction: Any = None
        self.latest_optimization: Any = None
        self.latest_mission: Any = None

        # Per-camera state (for Observe page)
        self.latest_detections: Dict[str, Any] = {}
        self.latest_observations: Dict[str, Any] = {}
        
        # Historical caches (for reporting/analytics)
        self.historical_size = historical_size
        self._historical_city_states = collections.deque(maxlen=historical_size)

    def update_cycle(
        self,
        timestamp: str,
        latency: float,
        camera_count: int,
        city_state: Any,
        prediction: Any,
        optimization: Any,
        mission: Any,
        detections: Dict[str, Any],
        observations: Dict[str, Any]
    ):
        self.cycle_id += 1
        self.timestamp = timestamp
        self.pipeline_latency = latency
        self.camera_count = camera_count

        self.latest_city_state = city_state
        self.latest_prediction = prediction
        self.latest_optimization = optimization
        self.latest_mission = mission
        self.latest_detections = detections
        self.latest_observations = observations

        if city_state:
            self._historical_city_states.append(city_state)

    def get_cycle_metadata(self) -> Dict[str, Any]:
        return {
            "cycle_id": self.cycle_id,
            "timestamp": self.timestamp,
            "latency": self.pipeline_latency,
            "camera_count": self.camera_count,
            "pipeline_version": self.pipeline_version,
            "schema_version": self.schema_version
        }
