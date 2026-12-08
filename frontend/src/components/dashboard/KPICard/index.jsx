import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { cn } from '@utils'
import { TrendBadge } from '../../common/Badge'

// =============================================
// KPI CARD — Live Telemetry Panel
// =============================================

const colorConfig = {
  cyan:    { text: 'text-cyan-400', border: 'border-cyan-500/30', glow: 'shadow-glow-cyan' },
  emerald: { text: 'text-emerald-400', border: 'border-emerald-500/30', glow: 'shadow-glow-green' },
  purple:  { text: 'text-purple-400', border: 'border-purple-500/30', glow: 'shadow-glow-purple' },
}

export function KPICard({ 
  title, 
  value, 
  unit, 
  trend, 
  trendLabel, 
  icon: Icon, 
  color = 'cyan' 
}) {
  const cfg = colorConfig[color] || colorConfig.cyan
  const isPositiveTrend = trend > 0

  return (
    <motion.div
      whileHover={{ scale: 1.01 }}
      className={cn(
        'relative flex flex-col p-3 bg-bg-elevated/80 backdrop-blur-md rounded-[3px]',
        'border border-border-default/50 hover:border-white/20 transition-all duration-300'
      )}
    >
      {/* Top Accent Line */}
      <div className={cn("absolute top-0 left-0 right-0 h-[1px] opacity-50", cfg.glow)} style={{ background: `linear-gradient(90deg, currentColor, transparent)` }} />

      <div className="flex items-center justify-between mb-2">
        <div className="flex items-center gap-2">
          {Icon && <Icon size={12} className={cn(cfg.text, "drop-shadow-[0_0_5px_currentColor]")} />}
          <span className="text-[10px] font-mono text-text-secondary uppercase tracking-widest">
            {title}
          </span>
        </div>
        {/* Live Indicator */}
        <div className="flex items-center gap-1 opacity-70">
          <div className={cn("w-1 h-1 rounded-full animate-pulse-fast", cfg.text.replace('text', 'bg'))} />
          <span className="text-[8px] font-mono text-text-tertiary uppercase tracking-wider">Live</span>
        </div>
      </div>

      <div className="flex items-end justify-between mt-1">
        <div className="flex items-baseline gap-1">
          <span className={cn('text-2xl font-mono font-light tracking-tight', cfg.text)}>
            {value}
          </span>
          {unit && (
            <span className="text-[10px] font-mono text-text-tertiary">{unit}</span>
          )}
        </div>
        
        {trend !== undefined && (
          <div className="flex flex-col items-end gap-0.5">
            <TrendBadge value={trend} positive={isPositiveTrend} />
            {trendLabel && (
              <span className="text-[8px] text-text-tertiary font-mono tracking-wider uppercase">
                {trendLabel}
              </span>
            )}
          </div>
        )}
      </div>
    </motion.div>
  )
}
