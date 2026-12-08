// =============================================
// UTILITY FUNCTIONS
// =============================================

import { clsx } from 'clsx'
import { twMerge } from 'tailwind-merge'

/**
 * Merge Tailwind classes safely (shadcn/ui pattern)
 */
export function cn(...inputs) {
  return twMerge(clsx(inputs))
}

/**
 * Format a relative time string ("2 min ago", "just now")
 */
export function formatRelativeTime(date) {
  const now = new Date()
  const diffMs = now - new Date(date)
  const diffSec = Math.floor(diffMs / 1000)
  const diffMin = Math.floor(diffSec / 60)
  const diffHr  = Math.floor(diffMin / 60)

  if (diffSec < 10) return 'just now'
  if (diffSec < 60) return `${diffSec}s ago`
  if (diffMin < 60) return `${diffMin} min ago`
  if (diffHr  < 24) return `${diffHr}h ago`
  return new Date(date).toLocaleDateString()
}

/**
 * Format a number with commas and optional unit
 */
export function formatNumber(value, { decimals = 0, unit = '', prefix = '' } = {}) {
  const num = typeof value === 'string' ? parseFloat(value) : value
  if (isNaN(num)) return '—'
  const formatted = num.toLocaleString('en-IN', {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  })
  return `${prefix}${formatted}${unit ? ` ${unit}` : ''}`
}

/**
 * Get color class based on LOS grade
 */
export function getLOSColor(grade) {
  const map = {
    A: { bg: 'bg-emerald-500/20', text: 'text-emerald-400', border: 'border-emerald-500/30', hex: '#10B981' },
    B: { bg: 'bg-emerald-400/20', text: 'text-emerald-300', border: 'border-emerald-400/30', hex: '#34D399' },
    C: { bg: 'bg-amber-500/20',   text: 'text-amber-400',   border: 'border-amber-500/30',   hex: '#FBBF24' },
    D: { bg: 'bg-orange-500/20',  text: 'text-orange-400',  border: 'border-orange-500/30',  hex: '#F97316' },
    E: { bg: 'bg-red-500/20',     text: 'text-red-400',     border: 'border-red-500/30',     hex: '#EF4444' },
    F: { bg: 'bg-red-900/30',     text: 'text-red-300',     border: 'border-red-700/40',     hex: '#7F1D1D' },
  }
  return map[grade] || map.C
}

/**
 * Get severity color config
 */
export function getSeverityColor(severity) {
  const map = {
    critical: { bg: 'bg-red-500/15',    text: 'text-red-400',    border: 'border-red-500/25',    glow: 'shadow-glow-red',   hex: '#EF4444', pulse: true },
    high:     { bg: 'bg-orange-500/15', text: 'text-orange-400', border: 'border-orange-500/25', glow: 'shadow-glow-amber', hex: '#F97316', pulse: false },
    medium:   { bg: 'bg-amber-500/15',  text: 'text-amber-400',  border: 'border-amber-500/25',  glow: '',                  hex: '#FBBF24', pulse: false },
    low:      { bg: 'bg-blue-500/15',   text: 'text-blue-400',   border: 'border-blue-500/25',   glow: '',                  hex: '#3B82F6', pulse: false },
    info:     { bg: 'bg-white/10',      text: 'text-text-secondary', border: 'border-white/10',  glow: '',                  hex: '#8B91B5', pulse: false },
  }
  return map[severity] || map.info
}

/**
 * Get camera status config
 */
export function getCameraStatusConfig(status, aiStatus) {
  if (status === 'offline') return { label: 'Offline', color: 'text-text-tertiary', dot: 'bg-white/30' }
  if (aiStatus === 'detecting') return { label: 'AI Active', color: 'text-cyan-400', dot: 'bg-cyan-500' }
  return { label: 'Online', color: 'text-emerald-400', dot: 'bg-emerald-500' }
}

/**
 * Truncate text with ellipsis
 */
export function truncate(str, maxLength = 50) {
  if (!str) return ''
  return str.length > maxLength ? str.slice(0, maxLength) + '…' : str
}

/**
 * Generate a random value within range (for demo data variation)
 */
export function randomInRange(min, max, decimals = 0) {
  const val = Math.random() * (max - min) + min
  return parseFloat(val.toFixed(decimals))
}

/**
 * Format bytes to human-readable size
 */
export function formatBytes(bytes) {
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 ** 2) return `${(bytes / 1024).toFixed(1)} KB`
  if (bytes < 1024 ** 3) return `${(bytes / 1024 ** 2).toFixed(1)} MB`
  return `${(bytes / 1024 ** 3).toFixed(1)} GB`
}

/**
 * Clamp a number between min and max
 */
export function clamp(value, min, max) {
  return Math.min(Math.max(value, min), max)
}

/**
 * Interpolate between two colors (hex) by a factor 0–1
 */
export function interpolateColor(color1, color2, factor) {
  const hex = (c) => parseInt(c, 16)
  const r1 = hex(color1.slice(1, 3)), g1 = hex(color1.slice(3, 5)), b1 = hex(color1.slice(5, 7))
  const r2 = hex(color2.slice(1, 3)), g2 = hex(color2.slice(3, 5)), b2 = hex(color2.slice(5, 7))
  const r = Math.round(r1 + (r2 - r1) * factor)
  const g = Math.round(g1 + (g2 - g1) * factor)
  const b = Math.round(b1 + (b2 - b1) * factor)
  return `#${r.toString(16).padStart(2, '0')}${g.toString(16).padStart(2, '0')}${b.toString(16).padStart(2, '0')}`
}

/**
 * Group array by key
 */
export function groupBy(arr, key) {
  return arr.reduce((acc, item) => {
    const group = item[key]
    if (!acc[group]) acc[group] = []
    acc[group].push(item)
    return acc
  }, {})
}

/**
 * Debounce function
 */
export function debounce(fn, delay) {
  let timer
  return (...args) => {
    clearTimeout(timer)
    timer = setTimeout(() => fn(...args), delay)
  }
}
