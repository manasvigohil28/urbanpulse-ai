// =============================================
// DATA: city.js
// Mock data for the city map layer (shared across pages)
// Replace with: services/api/index.js → FastAPI /traffic/* & /map/*
// =============================================

// Traffic density hotspots (for map circles)
export const TRAFFIC_ZONES = [
  { id: 'tz-1', lat: 19.121, lng: 72.840, density: 0.92, name: 'WEH — Andheri',  zone: 'Zone 4' },
  { id: 'tz-2', lat: 19.072, lng: 72.862, density: 0.78, name: 'BKC Junction',   zone: 'Zone 5' },
  { id: 'tz-3', lat: 19.045, lng: 72.856, density: 0.65, name: 'Kurla Station',  zone: 'Zone 5' },
  { id: 'tz-4', lat: 19.018, lng: 72.839, density: 0.45, name: 'Sion Circle',    zone: 'Zone 3' },
  { id: 'tz-5', lat: 18.935, lng: 72.823, density: 0.30, name: 'Marine Drive',   zone: 'Zone 1' },
  { id: 'tz-6', lat: 19.094, lng: 72.900, density: 0.72, name: 'Ghatkopar',      zone: 'Zone 5' },
  { id: 'tz-7', lat: 19.150, lng: 72.862, density: 0.55, name: 'Borivali',       zone: 'Zone 2' },
  { id: 'tz-8', lat: 19.060, lng: 72.830, density: 0.88, name: 'Bandra West',    zone: 'Zone 4' },
]

// Map incident markers
export const MAP_INCIDENTS = [
  { id: 'inc-001', lat: 19.12, lng: 72.84, severity: 'critical', type: 'collision',  label: 'WEH Collision' },
  { id: 'inc-002', lat: 19.07, lng: 72.86, severity: 'high',     type: 'breakdown',  label: 'BKC Breakdown' },
  { id: 'inc-003', lat: 18.97, lng: 72.83, severity: 'medium',   type: 'roadworks',  label: 'Sion Roadworks' },
]

// Top congested intersections (for predict + overview tables)
export const TOP_INTERSECTIONS = [
  { rank: 1, name: 'WEH × JVLR Junction',  zone: 'Zone 2', los: 'F', delay: '18.4 min', ai: true,  lat: 19.12, lng: 72.84 },
  { rank: 2, name: 'Andheri Station East',  zone: 'Zone 4', los: 'E', delay: '12.1 min', ai: true,  lat: 19.11, lng: 72.84 },
  { rank: 3, name: 'Bandra-Kurla Gate 4',   zone: 'Zone 5', los: 'E', delay: '10.8 min', ai: false, lat: 19.07, lng: 72.86 },
  { rank: 4, name: 'Kurla Station West',    zone: 'Zone 5', los: 'D', delay: '7.3 min',  ai: true,  lat: 19.07, lng: 72.88 },
  { rank: 5, name: 'Sion Circle',           zone: 'Zone 3', los: 'D', delay: '6.9 min',  ai: false, lat: 19.04, lng: 72.85 },
]

// LOS distribution for donut chart
export const LOS_DISTRIBUTION = [
  { grade: 'A', label: 'Free Flow',    count: 312, color: '#10B981', percentage: 36.8 },
  { grade: 'B', label: 'Stable',       count: 198, color: '#34D399', percentage: 23.4 },
  { grade: 'C', label: 'Approaching',  count: 156, color: '#FBBF24', percentage: 18.4 },
  { grade: 'D', label: 'Near Capacity',count: 98,  color: '#F97316', percentage: 11.6 },
  { grade: 'E', label: 'At Capacity',  count: 54,  color: '#EF4444', percentage: 6.4  },
  { grade: 'F', label: 'Breakdown',    count: 29,  color: '#7F1D1D', percentage: 3.4  },
]

// Traffic volume chart (hourly)
export const TRAFFIC_VOLUME_DATA = [
  { time: '00:00', vehicles: 1240, baseline: 1300 },
  { time: '01:00', vehicles: 820,  baseline: 900  },
  { time: '02:00', vehicles: 560,  baseline: 650  },
  { time: '03:00', vehicles: 430,  baseline: 520  },
  { time: '04:00', vehicles: 680,  baseline: 780  },
  { time: '05:00', vehicles: 1450, baseline: 1600 },
  { time: '06:00', vehicles: 3200, baseline: 3600 },
  { time: '07:00', vehicles: 5800, baseline: 6200 },
  { time: '08:00', vehicles: 7200, baseline: 8100 },
  { time: '09:00', vehicles: 6400, baseline: 7200 },
  { time: '10:00', vehicles: 5100, baseline: 5800, current: true },
  { time: '11:00', vehicles: 4800, baseline: 5400 },
  { time: '12:00', vehicles: 5600, baseline: 6100 },
]

// Congestion predictions (AI forecasts)
export const CONGESTION_PREDICTIONS = [
  { id: 'pred-001', zone: 'Western Express Hwy N', currentLOS: 'D', predictedLOS: 'F', horizon: '15 min', confidence: 94, severity: 'critical', lat: 19.12, lng: 72.84 },
  { id: 'pred-002', zone: 'Bandra-Worli Sea Link',  currentLOS: 'C', predictedLOS: 'E', horizon: '30 min', confidence: 87, severity: 'high',     lat: 19.03, lng: 72.81 },
  { id: 'pred-003', zone: 'Eastern Freeway',         currentLOS: 'B', predictedLOS: 'C', horizon: '60 min', confidence: 79, severity: 'medium',   lat: 18.97, lng: 72.83 },
]
