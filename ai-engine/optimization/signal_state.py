"""
UrbanPulse AI — Signal State
============================
Simulates or tracks the current green/yellow/red timings.
(For a real city, this would read from the physical controller.)
"""
from shared.schemas.optimization import SignalPlan

class SignalStateManager:
    def get_current_plan(self, intersection_name: str) -> SignalPlan:
        # Mocking the current state since we don't have a hardware controller.
        # Assume a standard 4-way balanced split.
        return SignalPlan(north_green=40, south_green=40, east_green=40, west_green=40)
