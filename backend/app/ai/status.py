from enum import Enum

class RuntimeStatus(str, Enum):
    LOADING = "LOADING"
    RUNNING = "RUNNING"
    PAUSED = "PAUSED"
    RECOVERING = "RECOVERING"
    ERROR = "ERROR"
