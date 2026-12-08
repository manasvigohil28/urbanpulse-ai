import { motion, AnimatePresence } from 'framer-motion'
import { Cpu, Activity, AlertTriangle, CheckCircle, Zap } from 'lucide-react'
import { cn } from '@utils'
import { Card, CardHeader, CardBody } from '../common/Card'
import { useDashboard } from '../../hooks/useDashboard'

// =============================================
// AI ACTIVITY FEED — live log derived from engine state
// =============================================

const STYLE = {
  alert:   { icon: AlertTriangle, color: 'text-amber-400' },
  info:    { icon: Activity,      color: 'text-cyan-400' },
  action:  { icon: Zap,           color: 'text-purple-400' },
  success: { icon: CheckCircle,   color: 'text-emerald-400' },
}

const clock = () =>
  new Date().toLocaleTimeString('en-GB', { hour12: false, hour: '2-digit', minute: '2-digit' })

/** Turn the current dashboard payload into a readable operations log. */
function buildEvents(data) {
  if (!data) return []
  const now = clock()
  const out = []

  for (const alert of data.alerts || []) {
    out.push({ id: `alert-${alert.id}`, time: now, type: 'alert', text: alert.title })

    // The description is a markdown brief; surface only its bullet lines,
    // one per feed entry, so the log stays scannable.
    const bullets = String(alert.description || '')
      .split('\n')
      .map((l) => l.trim())
      .filter((l) => l.startsWith('- '))
      .map((l) => l.slice(2))

    bullets.slice(0, 5).forEach((b, i) =>
      out.push({ id: `b-${alert.id}-${i}`, time: now, type: 'action', text: b })
    )

    for (const reason of (alert.decision_trace?.reasoning || []).slice(0, 2)) {
      out.push({ id: `why-${alert.id}-${reason.slice(0, 12)}`, time: now, type: 'info', text: reason })
    }
  }

  for (const rec of (data.signal_recommendations || []).slice(0, 4)) {
    out.push({
      id: `rec-${rec.id}`,
      type: 'action',
      time: now,
      text: `${rec.intersection}: ${rec.action}`,
    })
  }

  for (const kpi of data.kpis || []) {
    out.push({
      id: `kpi-${kpi.id}`,
      time: now,
      type: 'success',
      text: `${kpi.label}: ${kpi.value}${kpi.unit ? ' ' + kpi.unit : ''}`,
    })
  }

  return out.slice(0, 12)
}

export function AIActivityFeed({ className }) {
  const { data, isLoading } = useDashboard()
  const events = buildEvents(data)

  return (
    <Card className={cn('h-full flex flex-col', className)}>
      <CardHeader 
        title="Live AI Activity" 
        subtitle="System Log" 
        icon={Cpu}
        action={
          <div className="flex items-center gap-1.5 px-2 py-1 rounded bg-purple-500/10 border border-purple-500/20">
            <div className="w-1.5 h-1.5 rounded-full bg-purple-400 animate-pulse-fast shadow-glow-purple" />
            <span className="text-[9px] font-mono text-purple-400 uppercase tracking-widest">Active</span>
          </div>
        }
      />
      <CardBody className="flex-1 overflow-hidden relative p-0">
        {/* Top/Bottom gradient fades for the scroll effect */}
        <div className="absolute top-0 left-0 right-0 h-4 bg-gradient-to-b from-bg-elevated to-transparent z-10" />
        <div className="absolute bottom-0 left-0 right-0 h-4 bg-gradient-to-t from-bg-elevated to-transparent z-10" />
        
        <div className="h-full overflow-y-auto px-4 py-2 flex flex-col gap-0 scroll-hidden">
          {(isLoading || events.length === 0) && (
            <div className="flex items-center gap-2 px-2 py-6 text-[11px] text-text-tertiary">
              <Cpu size={12} className="animate-pulse" />
              {isLoading ? 'Connecting to AI engine...' : 'Engine idle - no events this cycle.'}
            </div>
          )}
          <AnimatePresence initial={false}>
            {events.map((event, index) => (
              <motion.div
                key={event.id}
                initial={{ opacity: 0, x: 20, height: 0 }}
                animate={{ opacity: 1, x: 0, height: 'auto' }}
                exit={{ opacity: 0, scale: 0.95 }}
                transition={{ duration: 0.3 }}
                className="relative pl-6 py-3 border-b border-white/[0.03] last:border-0 group"
              >
                {/* Timeline line */}
                <div className="absolute left-2.5 top-0 bottom-0 w-px bg-gradient-to-b from-white/10 via-white/5 to-transparent" />
                
                {/* Event Node */}
                <div className="absolute left-1.5 top-3.5 w-2 h-2 rounded-full bg-bg-elevated border border-white/20 group-hover:border-white/50 transition-colors z-10" />

                <div className="flex flex-col gap-1">
                  <div className="flex items-center gap-2">
                    <span className="text-[10px] font-mono text-text-tertiary">{event.time}</span>
                    {(() => {
                      const Icon = (STYLE[event.type] || STYLE.info).icon
                      return <Icon size={10} className={(STYLE[event.type] || STYLE.info).color} />
                    })()}
                  </div>
                  <p className="text-[11px] text-text-secondary leading-snug">
                    {event.text}
                  </p>
                </div>
              </motion.div>
            ))}
          </AnimatePresence>
        </div>
      </CardBody>
    </Card>
  )
}
