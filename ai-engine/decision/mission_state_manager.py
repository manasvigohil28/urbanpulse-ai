"""
UrbanPulse AI — Mission State Manager & Feedback Engine
=======================================================
Tracks the mission lifecycle and processes operator feedback.
"""
from shared.schemas.decision import MissionStatus, MissionFeedback

class MissionStateManager:
    def __init__(self):
        self.current_status = MissionStatus.DRAFT
        
    def transition(self, new_status: MissionStatus) -> MissionStatus:
        # In a real system, we'd enforce a valid state machine here
        self.current_status = new_status
        return self.current_status

class FeedbackEngine:
    def store_feedback(self, feedback: MissionFeedback):
        # In the future, this data feeds a Reinforcement Learning model.
        # For now, we simulate storing it.
        pass
