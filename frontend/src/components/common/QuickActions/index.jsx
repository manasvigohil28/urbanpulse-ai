import { motion } from 'framer-motion'
import { useRef, useEffect } from 'react'
import { toast } from 'sonner'
import {
  X, Zap, Navigation, AlertCircle, Radio, RefreshCw,
  Download, FileText, Target, TrafficCone
} from 'lucide-react'
import { useApp } from '@context/AppContext'
import { Button } from '@components/common/Button'
import { cn } from '@utils'

// =============================================
// QUICK ACTIONS PANEL â€” Dropdown from TopBar
// =============================================

const QUICK_ACTIONS = [
  {
    id: 'corridor',
    label: 'Activate Emergency Corridor',
    description: 'Create green wave for emergency vehicles',
    icon: Navigation,
    color: 'emerald',
    primary: true,
  },
  {
    id: 'incident',
    label: 'Report Incident',
    description: 'Log a new traffic incident on the map',
    icon: AlertCircle,
    color: 'red',
    primary: true,
  },
  {
    id: 'signal',
    label: 'Override Signal Timing',
    description: 'Manually adjust signal at intersection',
    icon: TrafficCone,
    color: 'amber',
    primary: true,
  },
  {
    id: 'broadcast',
    label: 'Broadcast Traffic Alert',
    description: 'Push alert to navigation app partners',
    icon: Radio,
    color: 'blue',
    primary: true,
  },
  {
    id: 'refresh',
    label: 'Refresh All Feeds',
    description: 'Force-refresh camera and sensor data',
    icon: RefreshCw,
    color: 'default',
    primary: false,
  },
  {
    id: 'export',
    label: 'Export Dashboard Data',
    description: 'Download current view as PDF/CSV',
    icon: Download,
    color: 'default',
    primary: false,
  },
  {
    id: 'report',
    label: 'Generate Shift Report',
    description: 'AI-generated report for this shift',
    icon: FileText,
    color: 'cyan',
    primary: false,
  },
  {
    id: 'optimize',
    label: 'Run AI Optimization',
    description: 'Optimize all signals in selected zone',
    icon: Target,
    color: 'violet',
    primary: false,
  },
]

const colorMap = {
  emerald: 'bg-emerald-500/15 text-emerald-400 group-hover:bg-emerald-500/25',
  red:     'bg-red-500/15 text-red-400 group-hover:bg-red-500/25',
  amber:   'bg-amber-500/15 text-amber-400 group-hover:bg-amber-500/25',
  blue:    'bg-primary-500/15 text-primary-400 group-hover:bg-primary-500/25',
  cyan:    'bg-cyan-500/15 text-cyan-400 group-hover:bg-cyan-500/25',
  violet:  'bg-violet-500/15 text-violet-400 group-hover:bg-violet-500/25',
  default: 'bg-white/[0.06] text-text-secondary group-hover:bg-white/[0.10]',
}

export default function QuickActionsPanel() {
  const { setQuickActionsOpen } = useApp()
  const panelRef = useRef(null)

  useEffect(() => {
    const handler = (e) => {
      if (panelRef.current && !panelRef.current.contains(e.target)) {
        setQuickActionsOpen(false)
      }
    }
    document.addEventListener('mousedown', handler)
    return () => document.removeEventListener('mousedown', handler)
  }, [setQuickActionsOpen])

  const handleAction = (action) => {
    setQuickActionsOpen(false)
    toast.success(`${action.label}`, {
      description: 'Action initiated. Check the activity log.',
      icon: 'âš¡',
    })
  }

  return (
    <motion.div
      ref={panelRef}
      initial={{ opacity: 0, y: -8, scale: 0.97 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      exit={{ opacity: 0, y: -8, scale: 0.97 }}
      transition={{ duration: 0.18, ease: [0.34, 1.56, 0.64, 1] }}
      className="fixed top-[72px] right-4 z-50 w-[340px] bg-bg-overlay border border-white/[0.12] rounded-xl shadow-el-4 overflow-hidden"
    >
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-3 border-b border-white/[0.08]">
        <div className="flex items-center gap-2">
          <Zap size={14} className="text-primary-400" />
          <span className="text-[13px] font-semibold text-text-primary">Quick Actions</span>
        </div>
        <button
          onClick={() => setQuickActionsOpen(false)}
          className="w-6 h-6 rounded-md flex items-center justify-center text-text-tertiary hover:text-text-primary hover:bg-white/[0.06] transition-colors"
        >
          <X size={12} />
        </button>
      </div>

      {/* Primary actions */}
      <div className="p-3 space-y-1">
        <p className="text-[10px] font-mono text-text-tertiary uppercase tracking-wider px-1 pb-1">Emergency Actions</p>
        {QUICK_ACTIONS.filter(a => a.primary).map((action, i) => {
          const Icon = action.icon
          return (
            <motion.button
              key={action.id}
              initial={{ opacity: 0, x: -6 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: i * 0.04 }}
              onClick={() => handleAction(action)}
              className="group w-full flex items-center gap-3 p-2.5 rounded-lg hover:bg-white/[0.05] transition-all duration-150 text-left"
            >
              <div className={cn('w-8 h-8 rounded-md flex items-center justify-center flex-shrink-0 transition-colors', colorMap[action.color])}>
                <Icon size={14} />
              </div>
              <div className="min-w-0">
                <div className="text-[12px] font-medium text-text-primary leading-tight">{action.label}</div>
                <div className="text-[10px] text-text-tertiary leading-tight mt-0.5">{action.description}</div>
              </div>
            </motion.button>
          )
        })}
      </div>

      <div className="mx-3 border-t border-white/[0.06]" />

      {/* Secondary actions */}
      <div className="p-3 space-y-1">
        <p className="text-[10px] font-mono text-text-tertiary uppercase tracking-wider px-1 pb-1">System Actions</p>
        {QUICK_ACTIONS.filter(a => !a.primary).map((action, i) => {
          const Icon = action.icon
          return (
            <motion.button
              key={action.id}
              initial={{ opacity: 0, x: -6 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: (i + 4) * 0.04 }}
              onClick={() => handleAction(action)}
              className="group w-full flex items-center gap-3 p-2 rounded-lg hover:bg-white/[0.05] transition-all duration-150 text-left"
            >
              <div className={cn('w-7 h-7 rounded-md flex items-center justify-center flex-shrink-0 transition-colors', colorMap[action.color])}>
                <Icon size={13} />
              </div>
              <div className="text-[12px] text-text-secondary group-hover:text-text-primary transition-colors">{action.label}</div>
            </motion.button>
          )
        })}
      </div>
    </motion.div>
  )
}

