// =============================================
// SERVICE: services/city/index.js
// Map configuration and city layers service.
// Replaces direct imports of @data/city in components.
// =============================================

import { TRAFFIC_ZONES, MAP_INCIDENTS } from '@data/city'

export const cityService = {
  /**
   * Get traffic zones / density hotspots for map overlay.
   */
  async getTrafficZones() {
    return TRAFFIC_ZONES
  },

  /**
   * Get live map incident markers.
   */
  async getMapIncidents() {
    return MAP_INCIDENTS
  },
}
