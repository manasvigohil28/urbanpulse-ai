"""
UrbanPulse AI — Emergency Response Engine
=========================================
Hijacks standard traffic logic when an emergency vehicle is detected.
"""
from shared.schemas.decision import EmergencyCorridor
from shared.schemas.optimization import OptimizedCitySignals

class EmergencyResponseEngine:
    def evaluate(self, signals: OptimizedCitySignals) -> EmergencyCorridor:
        # Mock logic to detect emergency from reasoning strings
        is_emergency = False
        v_type = ""
        route = []
        
        # Simplistic hackathon logic: we scan the reasoning for "ambulance"
        for o_int in signals.intersections:
            for r in o_int.reasoning:
                if "Emergency" in r or "Ambulance" in r:
                    is_emergency = True
                    v_type = "Ambulance"
                    route.append(o_int.intersection)
                    
        if is_emergency:
            # Add next intersection if green wave is active
            for o_int in signals.intersections:
                if o_int.intersection in route and o_int.coordination.green_wave and o_int.coordination.next_intersection:
                    if o_int.coordination.next_intersection not in route:
                        route.append(o_int.coordination.next_intersection)

            return EmergencyCorridor(
                active=True,
                vehicle_type=v_type,
                estimated_time_saved_s=167, # 2 min 47 sec
                vehicles_affected=42,
                route=route
            )
            
        return EmergencyCorridor(active=False)
