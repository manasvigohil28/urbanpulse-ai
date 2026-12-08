// =============================================
// CONFIG: theme.js
// Design system tokens as JS constants
// Mirrors tailwind.config.js for use in JS logic
// =============================================

export const COLORS = {
  primary:   { 400: '#2C91FF', 500: '#0072F5', 600: '#0059CC', DEFAULT: '#0072F5' },
  secondary: { 400: '#22D3EE', 500: '#06B6D4', 600: '#0891B2', DEFAULT: '#06B6D4' },
  accent:    { 400: '#A78BFA', 500: '#8B5CF6', 600: '#7C3AED', DEFAULT: '#8B5CF6' },
  emission:  { 400: '#FB923C', 500: '#F97316', 600: '#EA580C', DEFAULT: '#F97316' },

  bg: {
    base:     '#080A12',
    subtle:   '#0C0E1A',
    elevated: '#10131F',
    raised:   '#161926',
    overlay:  '#1C2030',
  },

  text: {
    primary:   '#F0F2FF',
    secondary: '#8B91B5',
    tertiary:  '#545880',
    accent:    '#0072F5',
    ai:        '#06B6D4',
  },

  // LOS (Level of Service) grades
  los: {
    A: { bg: '#10B981', text: '#D1FAE5', label: 'Free Flow' },
    B: { bg: '#34D399', text: '#ECFDF5', label: 'Stable' },
    C: { bg: '#FBBF24', text: '#FEF3C7', label: 'Approaching' },
    D: { bg: '#F97316', text: '#FFF7ED', label: 'Near Capacity' },
    E: { bg: '#EF4444', text: '#FEF2F2', label: 'At Capacity' },
    F: { bg: '#7F1D1D', text: '#FCA5A5', label: 'Breakdown' },
  },

  // Severity levels
  severity: {
    critical: { bg: '#EF444420', text: '#F87171', border: '#EF444430' },
    high:     { bg: '#F9731620', text: '#FB923C', border: '#F9731630' },
    medium:   { bg: '#FBBF2420', text: '#FCD34D', border: '#FBBF2430' },
    low:      { bg: '#0072F520', text: '#60A5FA', border: '#0072F530' },
    info:     { bg: '#FFFFFF10', text: '#8B91B5', border: '#FFFFFF10' },
  },
}

export const FONTS = {
  sans:    "'Inter', system-ui, sans-serif",
  display: "'Syne', 'Inter', sans-serif",
  mono:    "'IBM Plex Mono', 'Fira Code', monospace",
}

export const SHADOWS = {
  el1: '0 1px 3px rgba(0,0,0,0.4)',
  el2: '0 4px 12px rgba(0,0,0,0.5)',
  el3: '0 8px 24px rgba(0,0,0,0.6)',
  el4: '0 16px 48px rgba(0,0,0,0.7)',
  glowBlue:  '0 0 20px rgba(0,114,245,0.35)',
  glowCyan:  '0 0 20px rgba(6,182,212,0.35)',
  glowRed:   '0 0 20px rgba(239,68,68,0.35)',
  glowGreen: '0 0 20px rgba(16,185,129,0.35)',
}
