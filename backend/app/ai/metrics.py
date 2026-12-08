import psutil
from typing import Dict, Any
import time

class MetricsTracker:
    def __init__(self):
        self.fps: float = 0.0
        self.average_latency: float = 0.0
        self.dropped_frames: int = 0
        self.queue_size: int = 0
        self.total_frames: int = 0
        self._last_time = time.time()
        self._frame_count = 0
        self._started = time.time()

    @property
    def uptime_seconds(self) -> float:
        return time.time() - self._started

    def record_frame(self, latency_ms: float):
        self._frame_count += 1
        self.total_frames += 1
        self.average_latency = (self.average_latency * 0.9) + (latency_ms * 0.1)
        
        current_time = time.time()
        if current_time - self._last_time >= 1.0:
            self.fps = self._frame_count / (current_time - self._last_time)
            self._frame_count = 0
            self._last_time = current_time

    def get_system_metrics(self) -> Dict[str, Any]:
        return {
            "cpu_percent": psutil.cpu_percent(),
            "memory_percent": psutil.virtual_memory().percent,
            "fps": self.fps,
            "average_latency_ms": self.average_latency,
            "dropped_frames": self.dropped_frames,
            "queue_size": self.queue_size,
            "total_frames": self.total_frames,
            "uptime_seconds": round(self.uptime_seconds, 1),
        }
