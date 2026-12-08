"""
UrbanPulse AI — Intersection Constraints Model
==============================================
Defines the hard physical constraints that the AI must obey.
"""
from dataclasses import dataclass

@dataclass
class IntersectionConstraints:
    min_green: int = 15
    max_green: int = 90
    yellow_clearance: int = 4
    pedestrian_clearance: int = 12
    max_cycle_length: int = 180

class IntersectionModel:
    def get_constraints(self, intersection_name: str) -> IntersectionConstraints:
        # In a real system, this would load from a database based on the junction.
        return IntersectionConstraints()
