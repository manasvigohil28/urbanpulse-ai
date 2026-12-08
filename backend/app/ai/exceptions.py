class AIEngineError(Exception):
    """Base exception for AI Engine errors."""
    pass

class VisionError(AIEngineError):
    pass

class UnderstandingError(AIEngineError):
    pass

class PredictionError(AIEngineError):
    pass

class OptimizationError(AIEngineError):
    pass

class DecisionError(AIEngineError):
    pass
