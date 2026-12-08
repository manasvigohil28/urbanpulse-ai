import { cn } from '@utils'

// =============================================
// BADGE & STATUS INDICATORS (Cyber-Minimalist)
// =============================================

export function SeverityBadge({ severity, className }) {
  const cfg = {
    critical: 'bg-red-500/10 text-red-400 border-red-500/30 shadow-[0_0_8px_rgba(239,68,68,0.25)]',
    high:     'bg-orange-500/10 text-orange-400 border-orange-500/30 shadow-[0_0_8px_rgba(249,115,22,0.25)]',
    medium:   'bg-amber-500/10 text-amber-400 border-amber-500/30 shadow-[0_0_8px_rgba(245,158,11,0.25)]',
    low:      'bg-cyan-500/10 text-cyan-400 border-cyan-500/30 shadow-[0_0_8px_rgba(0,229,255,0.25)]',
    info:     'bg-white/[0.04] text-text-secondary border-white/[0.08]',
  }

  return (
    <span className={cn(
      'inline-flex items-center text-[9px] font-mono font-medium px-1.5 py-0.5',
      'rounded-[3px] uppercase tracking-[0.1em] border',
      cfg[severity] || cfg.info,
      className
    )}>
      {severity}
    </span>
  )
}

export function LOSBadge({ grade, showLabel, className }) {
  const cfg = {
    A: { cls: 'bg-emerald-500/10 text-emerald-400 border-emerald-500/40 shadow-glow-green', label: 'Free Flow' },
    B: { cls: 'bg-emerald-400/10 text-emerald-300 border-emerald-400/30 shadow-glow-green', label: 'Stable' },
    C: { cls: 'bg-amber-500/10 text-amber-400 border-amber-500/40 shadow-glow-amber',       label: 'Approaching' },
    D: { cls: 'bg-orange-500/10 text-orange-400 border-orange-500/40 shadow-glow-amber',    label: 'Near Capacity' },
    E: { cls: 'bg-red-500/10 text-red-400 border-red-500/40 shadow-glow-red',             label: 'At Capacity' },
    F: { cls: 'bg-red-900/20 text-red-300 border-red-700/50 shadow-[0_0_15px_rgba(185,28,28,0.5)]', label: 'Breakdown' },
  }
  const { cls, label } = cfg[grade] || cfg.C

  return (
    <span className={cn(
      'inline-flex items-center gap-1.5 text-[11px] font-mono font-bold px-2 py-0.5 rounded border',
      cls, className
    )}>
      <span>{grade}</span>
      {showLabel && <span className="font-normal opacity-70 text-[9px] tracking-wider border-l border-current pl-1.5 uppercase">{label}</span>}
    </span>
  )
}

export function StatusIndicator({ status, label, size = 'sm', className }) {
  const cfg = {
    online:   { dot: 'bg-emerald-400 shadow-[0_0_8px_rgba(16,185,129,0.8)]', text: 'text-emerald-400', pulse: false },
    offline:  { dot: 'bg-text-tertiary',    text: 'text-text-tertiary', pulse: false },
    warning:  { dot: 'bg-amber-400 shadow-[0_0_8px_rgba(245,158,11,0.8)]',   text: 'text-amber-400', pulse: false },
    critical: { dot: 'bg-red-500 shadow-[0_0_8px_rgba(239,68,68,0.8)]',     text: 'text-red-400', pulse: true },
    ai:       { dot: 'bg-cyan-400 shadow-[0_0_8px_rgba(0,229,255,0.8)]',    text: 'text-cyan-400', pulse: true },
    idle:     { dot: 'bg-white/20',    text: 'text-text-tertiary', pulse: false },
  }
  const { dot, text, pulse } = cfg[status] || cfg.idle
  const dotSize = size === 'xs' ? 'w-1.5 h-1.5' : 'w-2 h-2'

  return (
    <div className={cn('flex items-center gap-1.5', className)}>
      <div className={cn(dotSize, 'rounded-full flex-shrink-0', dot, pulse && 'animate-pulse-slow')} />
      {label && <span className={cn('text-[10px] font-mono tracking-wider uppercase', text)}>{label}</span>}
    </div>
  )
}

export function ConfidenceBadge({ value, className }) {
  const color = value >= 90 ? 'text-cyan-400 border-cyan-400/30 bg-cyan-400/10 shadow-glow-cyan' 
              : value >= 75 ? 'text-purple-400 border-purple-400/30 bg-purple-400/10 shadow-glow-purple' 
              : 'text-amber-400 border-amber-400/30 bg-amber-400/10 shadow-glow-amber'
  return (
    <span className={cn(
      'inline-flex items-center gap-1.5 text-[10px] font-mono px-1.5 py-0.5 rounded-[3px] border animate-pulse-slow', 
      color, 
      className
    )}>
      <span className="opacity-70 tracking-widest">AI</span>
      <span className="font-bold">{value}%</span>
    </span>
  )
}

export function Tag({ children, color = 'default', className }) {
  const colors = {
    default: 'bg-white/[0.02] text-text-secondary border-white/[0.05]',
    blue:    'bg-primary-500/10 text-primary-400 border-primary-500/20 shadow-[0_0_8px_rgba(0,114,245,0.15)]',
    cyan:    'bg-cyan-500/10 text-cyan-400 border-cyan-500/20 shadow-glow-cyan',
    green:   'bg-emerald-500/10 text-emerald-400 border-emerald-500/20 shadow-glow-green',
    amber:   'bg-amber-500/10 text-amber-400 border-amber-500/20 shadow-glow-amber',
    red:     'bg-red-500/10 text-red-400 border-red-500/20 shadow-glow-red',
    violet:  'bg-purple-500/10 text-purple-400 border-purple-500/20 shadow-glow-purple',
  }

  return (
    <span className={cn(
      'inline-flex items-center text-[9px] font-mono uppercase tracking-widest px-1.5 py-0.5 rounded-[3px] border',
      colors[color] || colors.default,
      className
    )}>
      {children}
    </span>
  )
}

export function TrendBadge({ value, unit = '%', positive: explicitPositive, className }) {
  const isPositive = explicitPositive !== undefined ? explicitPositive : value > 0

  return (
    <span className={cn(
      'inline-flex items-center gap-0.5 text-[10px] font-mono font-medium px-1 rounded-[3px]',
      isPositive ? 'text-emerald-400 bg-emerald-400/10' : 'text-amber-400 bg-amber-400/10',
      className
    )}>
      <span>{isPositive ? '▲' : '▼'}</span>
      <span>{Math.abs(value)}{unit}</span>
    </span>
  )
}
