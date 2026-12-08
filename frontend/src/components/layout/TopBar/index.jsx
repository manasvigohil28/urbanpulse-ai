import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { Bell, CloudSun, Activity, Cpu } from 'lucide-react'
import { cn } from '@utils'
import { useApp } from '@context/AppContext'
import { useDashboard } from '../../../hooks/useDashboard'
import { useAIContext } from '../../../providers/AIProvider'

// =============================================
// TOP BAR — Mission Status Header
// =============================================

function MetricGroup({ icon: Icon, label, value, valueClass, iconClass, glowClass }) {
  return (
    <div className="flex items-center gap-3 px-4 py-1.5 border-r border-border-default/50 last:border-0 relative group cursor-default">
      <div className={cn("relative flex items-center justify-center", iconClass)}>
        <Icon size={14} className="relative z-10" />
        <div className={cn("absolute inset-0 blur-md opacity-0 group-hover:opacity-100 transition-opacity", glowClass)} />
      </div>
      <div className="flex flex-col">
        <span className="text-[9px] font-mono text-text-tertiary uppercase tracking-widest">{label}</span>
        <span className={cn("text-xs font-mono tracking-wider font-medium", valueClass)}>{value}</span>
      </div>
    </div>
  )
}

function LiveClock() {
  const [time, setTime] = useState(new Date())

  useEffect(() => {
    const timer = setInterval(() => setTime(new Date()), 1000)
    return () => clearInterval(timer)
  }, [])

  const timeStr = time.toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false })
  const dateStr = time.toLocaleDateString('en-IN', { weekday: 'short', day: '2-digit', month: 'short', year: 'numeric' })

  return (
    <div className="hidden lg:flex flex-col items-end pr-4">
      <div className="font-mono text-[13px] font-medium text-text-primary tracking-widest tabular-nums">
        {timeStr}
      </div>
      <div className="font-mono text-[9px] text-text-tertiary tracking-[0.1em] uppercase">
        {dateStr}
      </div>
    </div>
  )
}

export default function TopBar() {
  const {
    notificationPanelOpen,
    setNotificationPanelOpen,
    unreadCount,
  } = useApp()

  const { data: dash } = useDashboard()
  const { systemHealth } = useAIContext()

  const health = dash?.city_health?.score ?? null
  const healthClass =
    health == null ? 'text-text-secondary'
      : health >= 80 ? 'text-emerald-400'
      : health >= 60 ? 'text-amber-400'
      : 'text-red-400'

  // Derive a traffic word from the worst live LOS the engine reports
  const losSeen = (dash?.signal_recommendations || []).length
  const critical = dash?.kpis?.find((k) => k.id === 'critical')?.value
  const trafficLabel =
    critical == null ? 'UNKNOWN'
      : Number(critical) > 0 ? 'CONGESTED'
      : losSeen > 0 ? 'MODERATE'
      : 'FREE FLOW'

  return (
    <header className="flex-shrink-0 h-[60px] flex items-center justify-between px-2 border-b border-border-default bg-bg-base/80 backdrop-blur-md z-40 relative">
      {/* Subtle bottom inner light */}
      <div className="absolute bottom-0 left-0 right-0 h-[1px] bg-gradient-to-r from-transparent via-white/5 to-transparent" />

      {/* Left: Mission Title */}
      <div className="flex items-center gap-4 pl-4 pr-6 border-r border-border-default/50 h-full">
        <div className="flex flex-col justify-center">
          <div className="text-[10px] font-mono text-cyan-400 tracking-[0.2em] uppercase flex items-center gap-2 mb-0.5">
            <div className="w-1.5 h-1.5 bg-cyan-400 rounded-sm shadow-glow-cyan animate-pulse-slow" />
            MISSION STATUS
          </div>
          <div className="text-[13px] font-medium text-text-primary tracking-wide">
            {dash?.mission_status ? `${dash.mission_status} — City Operations` : 'Awaiting AI engine'}
          </div>
        </div>
      </div>

      {/* Center: Operational Metrics */}
      <div className="flex-1 flex items-center h-full">
        <MetricGroup 
          icon={Activity} 
          label="City Health" 
          value={health != null ? `${health}%` : '--'} 
          valueClass={healthClass}
          iconClass={healthClass}
          glowClass="bg-emerald-400/30"
        />
        <MetricGroup 
          icon={Cpu} 
          label="AI Core" 
          value={systemHealth?.ai_engine || 'OFFLINE'} 
          valueClass={systemHealth?.ai_engine === 'RUNNING' ? 'text-purple-400' : 'text-amber-400'}
          iconClass="text-purple-400"
          glowClass="bg-purple-400/30"
        />
        <MetricGroup 
          icon={Activity} 
          label="Traffic" 
          value={trafficLabel} 
          valueClass="text-amber-400" 
          iconClass="text-amber-400"
          glowClass="bg-amber-400/30"
        />
        <MetricGroup 
          icon={CloudSun} 
          label="Cameras" 
          value={`${systemHealth?.pipeline?.cameras ?? 0} LIVE`} 
          valueClass="text-text-secondary" 
          iconClass="text-text-secondary"
          glowClass="bg-white/10"
        />
      </div>

      {/* Right: Clock & Actions */}
      <div className="flex items-center gap-3 h-full">
        <LiveClock />

        <div className="h-8 w-px bg-border-default/50 mx-1" />

        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={() => setNotificationPanelOpen(v => !v)}
          className={cn(
            'relative w-9 h-9 rounded bg-white/[0.02] border border-white/[0.05] flex items-center justify-center transition-colors',
            notificationPanelOpen
              ? 'bg-white/10 border-white/20 text-white'
              : 'text-text-secondary hover:text-text-primary hover:bg-white/[0.04]'
          )}
        >
          <Bell size={15} />
          {unreadCount > 0 && (
            <motion.span
              initial={{ scale: 0 }}
              animate={{ scale: 1 }}
              className="absolute -top-1 -right-1 min-w-[14px] h-[14px] rounded bg-red-500 text-white text-[9px] font-mono font-bold flex items-center justify-center px-0.5 shadow-glow-red"
            >
              {unreadCount}
            </motion.span>
          )}
        </motion.button>
        
        {/* User profile minimal */}
        <div className="w-8 h-8 rounded bg-gradient-to-br from-bg-elevated to-bg-overlay border border-white/[0.05] flex items-center justify-center text-[10px] font-mono text-text-tertiary mr-2 cursor-pointer hover:text-text-primary hover:border-white/20 transition-all">
          OP
        </div>
      </div>
    </header>
  )
}
