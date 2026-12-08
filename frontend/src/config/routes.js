// =============================================
// CONFIG: routes.js
// Application route definitions + navigation metadata
// =============================================

import {
  LayoutDashboard, Eye, TrendingUp, Zap,
  FlaskConical, Leaf, FileText, Brain, Settings,
} from 'lucide-react'

export const ROUTES = {
  OVERVIEW:     '/',
  OBSERVE:      '/observe',
  PREDICT:      '/predict',
  OPTIMIZE:     '/optimize',
  SIMULATE:     '/simulate',
  DECISION:     '/decision',
  HEALTH:       '/health',
  RUNTIME:      '/runtime',
  MEASURE:      '/measure',
  REPORTS:      '/reports',
  COPILOT:      '/copilot',
  SETTINGS:     '/settings',
  NOT_FOUND:    '*',
}

// Primary sidebar navigation
export const NAV_PRIMARY = [
  {
    id: 'overview',
    label: 'Overview',
    path: ROUTES.OVERVIEW,
    icon: LayoutDashboard,
    description: 'Command Center Dashboard',
    exact: true,
  },
  {
    id: 'decision',
    label: 'Decision Center',
    path: ROUTES.DECISION,
    icon: Zap,
    description: 'AI Mission Control',
  },
  {
    id: 'observe',
    label: 'Observe',
    path: ROUTES.OBSERVE,
    icon: Eye,
    description: 'Live CCTV & Digital Twin',
    badge: null,
  },
  {
    id: 'predict',
    label: 'Predict',
    path: ROUTES.PREDICT,
    icon: TrendingUp,
    description: 'AI Traffic Forecasting',
  },
  {
    id: 'optimize',
    label: 'Optimize',
    path: ROUTES.OPTIMIZE,
    icon: Zap,
    description: 'Dynamic Signal Optimization',
  },
  {
    id: 'simulate',
    label: 'Simulate',
    path: ROUTES.SIMULATE,
    icon: FlaskConical,
    description: 'Scenario Simulation Engine',
  },
  {
    id: 'measure',
    label: 'Measure',
    path: ROUTES.MEASURE,
    icon: Leaf,
    description: 'Sustainability & Emissions',
  },
  {
    id: 'reports',
    label: 'Reports',
    path: ROUTES.REPORTS,
    icon: FileText,
    description: 'Intelligence Reports',
  },
]

// Bottom navigation items
export const NAV_BOTTOM = [
  {
    id: 'health',
    label: 'Health Panel',
    path: ROUTES.HEALTH,
    icon: FlaskConical,
    description: 'AI System Health',
  },
  {
    id: 'runtime',
    label: 'Runtime Monitor',
    path: ROUTES.RUNTIME,
    icon: Zap,
    description: 'AI Pipeline Execution',
  },
  {
    id: 'copilot',
    label: 'AI Copilot',
    path: ROUTES.COPILOT,
    icon: Brain,
    description: 'Chat with UrbanPulse AI',
    highlight: true,
  },
  {
    id: 'settings',
    label: 'Settings',
    path: ROUTES.SETTINGS,
    icon: Settings,
    description: 'System Configuration',
  },
]

export const ALL_NAV = [...NAV_PRIMARY, ...NAV_BOTTOM]

// Compatibility exports
export const NAV_ITEMS = NAV_PRIMARY
export const NAV_BOTTOM_ITEMS = NAV_BOTTOM
