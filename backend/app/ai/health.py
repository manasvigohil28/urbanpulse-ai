from app.ai.status import RuntimeStatus
from typing import Dict, Any

class HealthMonitor:
    def __init__(self, metrics_tracker):
        self.status = RuntimeStatus.LOADING
        self.metrics_tracker = metrics_tracker
        self.last_error = None

    def set_status(self, status: RuntimeStatus, error: str = None):
        self.status = status
        if error:
            self.last_error = error

    def get_health(self) -> Dict[str, Any]:
        return {
            "status": self.status.value,
            "system_metrics": self.metrics_tracker.get_system_metrics(),
            "last_error": self.last_error
        }
