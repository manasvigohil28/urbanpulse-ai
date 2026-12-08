// =============================================
// DATA: simulation.js
// Mock data for Simulation domain
// Replace with: services/simulation/index.js → FastAPI /simulation/*
// =============================================

export const SCENARIO_TYPES = [
  { id: 'infrastructure', label: 'Infrastructure Change', desc: 'Model new roads, bridges, or lane modifications',       icon: '🏗️' },
  { id: 'event',          label: 'Event Simulation',      desc: 'Model traffic impact of concerts, matches, or rallies', icon: '🎯' },
  { id: 'policy',         label: 'Policy Test',           desc: 'Test congestion pricing, bus lanes, or pedestrian zones', icon: '📋' },
  { id: 'emergency',      label: 'Emergency Response',    desc: 'Simulate disaster or major incident scenarios',         icon: '🚨' },
]

export const SAVED_SCENARIOS = [
  {
    id: 'scn-001',
    name: 'Bus-Only Lane — MG Road',
    type: 'policy',
    status: 'complete',
    iterations: 500,
    co2Impact: '-18%',
    delayImpact: '-12%',
    throughputImpact: '+11%',
    date: '2 days ago',
    aiRank: 1,
  },
  {
    id: 'scn-002',
    name: 'Metro Phase 3 Corridor Impact',
    type: 'infrastructure',
    status: 'complete',
    iterations: 1000,
    co2Impact: '-34%',
    delayImpact: '-28%',
    throughputImpact: '+22%',
    date: '1 week ago',
    aiRank: 2,
  },
  {
    id: 'scn-003',
    name: 'Wankhede Match — Evening Rush',
    type: 'event',
    status: 'complete',
    iterations: 250,
    co2Impact: '+22%',
    delayImpact: '+41%',
    throughputImpact: '-18%',
    date: '3 days ago',
    aiRank: 3,
  },
]

export const SIMULATION_RESULTS = [
  { scenario: 'Baseline',   delay: 18, throughput: 5200, co2: 42 },
  { scenario: 'Bus Lane',   delay: 15, throughput: 5800, co2: 34 },
  { scenario: 'Signal Opt', delay: 12, throughput: 6100, co2: 28 },
  { scenario: 'Combined',   delay: 10, throughput: 6500, co2: 22 },
]

export const AI_COPILOT_MESSAGES = [
  {
    id: 'msg-001',
    role: 'assistant',
    content: "Good morning! I've analyzed overnight data and prepared your shift briefing. **3 watch zones** identified for the morning peak. Western Express Highway NB is the highest priority — action recommended by 08:30 AM.",
    timestamp: new Date(Date.now() - 45 * 60000),
    confidence: 94,
  },
  {
    id: 'msg-002',
    role: 'user',
    content: "What will happen on Marine Drive if there's a cricket match at Wankhede tonight?",
    timestamp: new Date(Date.now() - 5 * 60000),
  },
  {
    id: 'msg-003',
    role: 'assistant',
    content: "Based on historical match data (last 12 events) and current traffic patterns:\n\n• **Pre-match (5:30–7:00 PM)**: 34% traffic surge on Marine Drive. LOS drops from B → D.\n• **Peak (7:00–7:30 PM)**: LOS E on Nariman Point intersection. Estimated 18-minute delay.\n• **Post-match (10:00–11:30 PM)**: 47% surge. LOS F risk on Veer Nariman Road.\n\n**AI Recommendation**: Pre-position 4 officers by 6:15 PM. Activate pre-configured Event Signal Plan B at 6:00 PM.",
    timestamp: new Date(Date.now() - 4 * 60000),
    confidence: 89,
  },
]
