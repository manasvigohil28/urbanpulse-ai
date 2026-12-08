"""
UrbanPulse AI — Green Time Allocator
====================================
Converts ratios into actual seconds while strictly obeying constraints.
"""
from typing import Tuple
from shared.schemas.optimization import SignalPlan
from optimization.intersection_model import IntersectionConstraints

class GreenTimeAllocator:
    def allocate(self, ratios: Tuple[float, float, float, float], constraints: IntersectionConstraints) -> SignalPlan:
        # Determine total green budget. Cycle = total green + (4 * yellow) + ped clearances
        budget = constraints.max_cycle_length - (4 * constraints.yellow_clearance)
        
        n = max(constraints.min_green, min(constraints.max_green, int(budget * ratios[0])))
        s = max(constraints.min_green, min(constraints.max_green, int(budget * ratios[1])))
        e = max(constraints.min_green, min(constraints.max_green, int(budget * ratios[2])))
        w = max(constraints.min_green, min(constraints.max_green, int(budget * ratios[3])))
        
        return SignalPlan(north_green=n, south_green=s, east_green=e, west_green=w)
