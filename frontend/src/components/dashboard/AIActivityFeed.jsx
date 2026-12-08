import { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Cpu, Activity, AlertTriangle, CheckCircle, Zap } from 'lucide-react'
import { cn } from '@utils'
import { Card, CardHeader, CardBody } from '../common/Card'

// =============================================
// AI ACTIVITY FEED — Live Log of AI Actions
// =============================================

const INITIAL_EVENTS = [
  { id: 1, time: '09:31', type: 'alert', text: 'AI detected abnormal congestion on I-95 North.', icon: AlertTriangle, color: 'text-amber-400' },
  { id: 2, time: '09:31', type: 'info', text: 'Queue estimation complete. 82% severity.', icon: Activity, color: 'text-cyan-400' },
  { id: 3, time: '09:32', type: 'action', text: 'Optimized Signal Plan Generated.', icon: Zap, color: 'text-purple-400' },
  { id: 4, time: '09:33', type: 'success', text: 'Estimated CO₂ reduction: 12.3%', icon: CheckCircle, color: 'text-emerald-400' },
]

export function AIActivityFeed({ className }) {
  const [events, setEvents] = useState(INITIAL_EVENTS)

  // Synthetic noise to make it feel alive
  useEffect(() => {
    const timer = setInterval(() => {
      // Just a subtle pulse update or adding a new event occasionally
      if (Math.random() > 0.8 && events.length < 10) {
        const newEvent = {
          id: Date.now(),
          time: new Date().toLocaleTimeString('en-US', { hour12: false, hour: '2-digit', minute: '2-digit' }),
          type: 'info',
          text: 'Continuously monitoring junction throughput.',
          icon: Cpu,
          color: 'text-text-tertiary'
        }
        setEvents(prev => [newEvent, ...prev].slice(0, 8)) // keep latest 8
      }
    }, 5000)
    return () => clearInterval(timer)
  }, [events])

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
                    <event.icon size={10} className={event.color} />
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
