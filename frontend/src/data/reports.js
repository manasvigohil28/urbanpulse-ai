// =============================================
// DATA: reports.js
// Mock data for Reports domain
// Replace with: services/api/index.js → FastAPI /reports/*
// =============================================

export const REPORT_TEMPLATES = [
  { id: 'daily',    name: 'Daily Operator Briefing',    desc: 'AI-generated shift summary with KPIs, incidents, and recommendations',  tag: 'Daily',      color: 'blue',    icon: '📋' },
  { id: 'weekly',   name: 'Weekly Analytics Report',    desc: 'Network performance trends, LOS analysis, and signal optimization outcomes', tag: 'Weekly', color: 'cyan',    icon: '📊' },
  { id: 'emission', name: 'Emission Audit Report',      desc: 'CO₂ tracking, attribution, and CPCB compliance data',                   tag: 'Compliance', color: 'green',   icon: '🌱' },
  { id: 'council',  name: 'City Council Presentation',  desc: 'Executive summary with key achievements for city leadership',            tag: 'Executive',  color: 'violet',  icon: '🏛️' },
  { id: 'incident', name: 'Incident Response Report',   desc: 'Timeline, response metrics, and lessons learned for all incidents',     tag: 'Operations', color: 'amber',   icon: '🚨' },
  { id: 'custom',   name: 'Custom Report Builder',      desc: 'Drag-and-drop widget selector with your choice of metrics and date ranges', tag: 'Custom',  color: 'default', icon: '⚙️' },
]

export const RECENT_REPORTS = [
  { id: 'rpt-001', name: 'Morning Shift Briefing — Jul 16, 2026', type: 'Daily',      size: '1.2 MB', generatedAt: new Date(Date.now() - 3 * 60 * 60000), status: 'ready' },
  { id: 'rpt-002', name: 'Weekly Analytics — Week 28, 2026',      type: 'Weekly',     size: '4.7 MB', generatedAt: new Date(Date.now() - 2 * 24 * 60 * 60000), status: 'ready' },
  { id: 'rpt-003', name: 'Emission Audit — June 2026',            type: 'Compliance', size: '8.1 MB', generatedAt: new Date(Date.now() - 5 * 24 * 60 * 60000), status: 'ready' },
  { id: 'rpt-004', name: 'City Council — Q2 2026 Summary',        type: 'Executive',  size: '2.4 MB', generatedAt: new Date(Date.now() - 7 * 24 * 60 * 60000), status: 'ready' },
]

// Sustainability / Emissions
export const SUSTAINABILITY_METRICS = {
  co2Today:        42.7,
  co2Target:       55,
  co2Avoided:      12.4,
  noxLevel:        'Moderate',
  pm25:            68,
  pm25Grade:       'Moderate',
  treesEquivalent: 412,
  weeklyReduction: 8.2,
}

export const EMISSION_DATA = [
  { hour: '06:00', co2: 18.2, nox: 4.1, pm25: 2.8, avoided: 3.2 },
  { hour: '07:00', co2: 34.6, nox: 7.8, pm25: 5.1, avoided: 6.8 },
  { hour: '08:00', co2: 42.1, nox: 9.4, pm25: 6.3, avoided: 8.4 },
  { hour: '09:00', co2: 38.7, nox: 8.6, pm25: 5.8, avoided: 7.6 },
  { hour: '10:00', co2: 31.2, nox: 7.0, pm25: 4.7, avoided: 6.1, current: true },
]

export const WEEKLY_EMISSION_DATA = [
  { day: 'Mon', co2: 48.2, avoided: 8.4  },
  { day: 'Tue', co2: 52.1, avoided: 6.2  },
  { day: 'Wed', co2: 44.8, avoided: 10.8 },
  { day: 'Thu', co2: 51.3, avoided: 7.1  },
  { day: 'Fri', co2: 58.6, avoided: 5.8  },
  { day: 'Sat', co2: 39.2, avoided: 14.2 },
  { day: 'Sun', co2: 31.4, avoided: 18.6 },
]

export const EMISSION_ATTRIBUTION = [
  { action: 'Signal Timing AI',      saved: 18.4 },
  { action: 'Green Corridors',       saved: 8.2  },
  { action: 'Route Optimization',    saved: 7.6  },
  { action: 'Incident Response',     saved: 4.1  },
  { action: 'Dynamic Speed Mgmt',    saved: 3.2  },
]
