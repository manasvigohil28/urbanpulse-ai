"""
UrbanPulse AI — Impact Estimator
================================
Estimates the quantifiable benefits of the optimized signal plan vs the current plan.
"""
from shared.schemas.optimization import SignalPlan, ImpactEstimate, CoordinationPlan

class ImpactEstimator:
    def estimate(self, current: SignalPlan, optimized: SignalPlan, pressure: float, coord: CoordinationPlan) -> ImpactEstimate:
        # Calculate how much green time was added to the main phases (North)
        curr_main = current.north_green
        opt_main = optimized.north_green
        
        diff_percent = ((opt_main - curr_main) / curr_main) * 100.0 if curr_main > 0 else 0
        
        # Heuristics for impact
        delay_red = min(40.0, max(0.0, diff_percent * 0.8))
        queue_red = min(50.0, max(0.0, diff_percent * 1.1))
        
        # If green wave is enabled, massive boost to fuel and co2 savings (less stop-and-go)
        gw_multiplier = 1.5 if coord.green_wave else 1.0
        
        fuel_saved = min(30.0, max(0.0, diff_percent * 0.5 * gw_multiplier))
        co2_red = min(35.0, max(0.0, diff_percent * 0.6 * gw_multiplier))
        spd_gain = min(25.0, max(0.0, diff_percent * 0.4 * gw_multiplier))
        
        # If no change, return 0s
        if diff_percent <= 0:
            return ImpactEstimate(0.0, 0.0, 0.0, 0.0, 0.0)
            
        return ImpactEstimate(
            delay_reduction_percent=delay_red,
            queue_reduction_percent=queue_red,
            fuel_saved_percent=fuel_saved,
            co2_reduction_percent=co2_red,
            average_speed_gain_percent=spd_gain
        )
