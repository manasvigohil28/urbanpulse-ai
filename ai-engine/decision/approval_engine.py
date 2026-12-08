"""
UrbanPulse AI — Approval Engine
===============================
Determines if a human operator needs to approve the mission.
"""
from shared.schemas.decision import EmergencyCorridor

class ApprovalEngine:
    def requires_approval(self, priority_level: str, emergency: EmergencyCorridor) -> bool:
        # If it's a critical emergency, AI auto-executes immediately.
        if emergency.active:
            return False
            
        # If it's standard routine optimization, AI auto-executes.
        if priority_level == "LOW":
            return False
            
        # If it's HIGH or CRITICAL congestion (not emergency), human must review 
        # before changing large segments of the city during rush hour.
        if priority_level in ["HIGH", "CRITICAL"]:
            return True
            
        return False
