"""
UrbanPulse AI — Optimization Summary Generator
==============================================
Creates the AI Mission Brief for the dashboard.
"""
from typing import List
from shared.schemas.optimization import OptimizedIntersection, OptimizationSummary

class OptimizationSummaryGenerator:
    def generate(self, optimized_list: List[OptimizedIntersection]) -> OptimizationSummary:
        if not optimized_list:
            return OptimizationSummary(0, "None", 0.0, 0.0, False)
            
        optimized_count = sum(1 for o in optimized_list if o.expected_impact.delay_reduction_percent > 0)
        
        highest_prio_val = -1
        highest_prio_name = "None"
        
        prio_map = {"LOW": 1, "MEDIUM": 2, "HIGH": 3, "CRITICAL": 4}
        
        total_delay_red = 0.0
        total_co2_red = 0.0
        green_wave = False
        
        for o in optimized_list:
            pval = prio_map.get(o.priority, 0)
            if pval > highest_prio_val:
                highest_prio_val = pval
                highest_prio_name = o.intersection
                
            total_delay_red += o.expected_impact.delay_reduction_percent
            total_co2_red += o.expected_impact.co2_reduction_percent
            
            if o.coordination.green_wave:
                green_wave = True
                
        avg_delay = total_delay_red / len(optimized_list)
        avg_co2 = total_co2_red / len(optimized_list)
        
        return OptimizationSummary(
            signals_optimized=optimized_count,
            highest_priority_intersection=highest_prio_name,
            expected_city_delay_reduction=avg_delay,
            expected_city_co2_reduction=avg_co2,
            green_wave_enabled=green_wave
        )
