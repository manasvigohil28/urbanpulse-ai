// =============================================
// CONFIG: map.js
// All Leaflet / city map configuration
// =============================================

export const MAP_CONFIG = {
  // Ahmedabad city center
  center: [23.0225, 72.5714],
  zoom: 12,
  minZoom: 10,
  maxZoom: 18,

  // Dark tile layer (CartoDB)
  // OpenStreetMap standard tiles — no API key. Rendered dark via the
  // `.map-dark-tiles` CSS filter (see styles/globals.css) so the basemap
  // matches the control-room theme without a paid provider.
  tileUrl: 'https://tile.openstreetmap.org/{z}/{x}/{y}.png',
  attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
}

// Ahmedabad administrative zones
export const CITY_ZONES = [
  { id: 'zone-1', label: 'Zone 1 — South',   center: [22.980, 72.580], color: '#0072F5' },
  { id: 'zone-2', label: 'Zone 2 — North',   center: [23.060, 72.580], color: '#06B6D4' },
  { id: 'zone-3', label: 'Zone 3 — Central', center: [23.025, 72.585], color: '#8B5CF6' },
  { id: 'zone-4', label: 'Zone 4 — West',    center: [23.030, 72.520], color: '#F97316' },
  { id: 'zone-5', label: 'Zone 5 — East',    center: [23.020, 72.630], color: '#10B981' },
]

// Traffic density → LOS color
export const DENSITY_COLORS = {
  critical: '#EF4444',  // > 85% — LOS F
  high:     '#F97316',  // > 70% — LOS E
  medium:   '#FBBF24',  // > 55% — LOS D
  low:      '#34D399',  // > 40% — LOS B/C
  free:     '#10B981',  // <= 40% — LOS A
}

export function getDensityColor(density) {
  if (density > 0.85) return DENSITY_COLORS.critical
  if (density > 0.70) return DENSITY_COLORS.high
  if (density > 0.55) return DENSITY_COLORS.medium
  if (density > 0.40) return DENSITY_COLORS.low
  return DENSITY_COLORS.free
}

// Available map layers
export const MAP_LAYERS = [
  { id: 'traffic',    label: 'Traffic Flow',     defaultActive: true },
  { id: 'incidents',  label: 'Incidents',         defaultActive: true },
  { id: 'cameras',    label: 'Cameras',           defaultActive: false },
  { id: 'signals',    label: 'Signal States',     defaultActive: false },
  { id: 'emissions',  label: 'Emission Zones',    defaultActive: false },
  { id: 'heatmap',    label: 'Density Heatmap',   defaultActive: false },
  { id: 'routes',     label: 'Alt Routes',        defaultActive: false },
]
