import json
import logging
from pathlib import Path
from app.ai.context import AIContext

logger = logging.getLogger("Recorder")

class PipelineRecorder:
    def __init__(self, storage_dir: str = "storage/recordings"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)

    def record_cycle(self, context: AIContext):
        try:
            if not context.mission:
                return
            date_str = context.timestamp[:10] if context.timestamp else "unknown_date"
            filepath = self.storage_dir / f"{context.camera_id}_{date_str}.jsonl"
            
            record = {
                "timestamp": context.timestamp,
                "camera_id": context.camera_id,
                "mission": context.mission.to_dict() if hasattr(context.mission, "to_dict") else str(context.mission),
                "metrics": context.metrics.__dict__
            }
            
            with open(filepath, "a") as f:
                f.write(json.dumps(record) + "\n")
        except Exception as e:
            logger.error(f"Failed to record cycle: {e}")
