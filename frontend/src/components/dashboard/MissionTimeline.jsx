import { motion, AnimatePresence } from 'framer-motion'
import { Video, Activity, BrainCircuit, Zap, ArrowDown, Leaf } from 'lucide-react'
import { cn } from '@utils'
import { useMission } from '../../hooks/useMission'

// =============================================
// MISSION TIMELINE — chronological events from the live CityMission
// =============================================

// Map an event name onto an icon by keyword; order matters.
const ICON_RULES = [
  [/detect|camera|vision/i, Video, 'text-amber-400'],
  [/queue|observ|understand/i, Activity, 'text-cyan-400'],
  [/predict|forecast/i, BrainCircuit, 'text-purple-400'],
  [/optimi|signal|green/i, Zap, 'text-emerald-400'],
  [/co2|emission|fuel/i, Leaf, 'text-emerald-400'],
]

function decorate(name) {
  for (const [re, icon, color] of ICON_RULES) {
    if (re.test(name)) return { icon, color }
  }
  return { icon: ArrowDown, color: 'text-blue-400' }
}

function shortTime(ts) {
  if (!ts) return '--:--'
  const raw = String(ts)
  // Engine emits a bare "HH:MM"
  if (/^\d{2}:\d{2}$/.test(raw)) return raw
  // ISO-8601 -> take the clock portion
  const iso = raw.match(/\d{2}:\d{2}/)
  if (iso) return iso[0]
  const d = new Date(raw)
  return Number.isNaN(d.getTime())
    ? '--:--'
    : d.toLocaleTimeString('en-GB', { hour12: false, hour: '2-digit', minute: '2-digit' })
}

export function MissionTimeline({ className }) {
  const { data } = useMission()

  const activeEvents = (data?.active_mission?.timeline || []).map((ev, i) => ({
    id: `${ev.timestamp}-${i}`,
    time: shortTime(ev.timestamp),
    text: ev.event_name,
    ...decorate(ev.event_name || ''),
  }))

  return (
    <div className={cn('w-full h-[72px] bg-bg-elevated/80 backdrop-blur-md border border-border-default/50 rounded flex items-center px-6 relative overflow-hidden', className)}>
      {/* Subtle top inner light for depth */}
      <div className="absolute top-0 left-0 right-0 h-[1px] bg-gradient-to-r from-transparent via-white/5 to-transparent" />
      
      <div className="text-[10px] font-mono text-cyan-400 tracking-[0.2em] uppercase mr-8 flex-shrink-0 flex items-center gap-2">
        <div className="w-1.5 h-1.5 rounded-full bg-cyan-400 shadow-glow-cyan animate-pulse-slow" />
        Mission Timeline
      </div>

      <div className="flex-1 flex items-center h-full relative">
        {/* Background track line */}
        <div className="absolute left-0 right-0 top-1/2 h-px bg-white/[0.04] -translate-y-1/2 z-0" />
        
        <div className="flex items-center gap-8 z-10 w-full overflow-x-auto scroll-hidden px-4">
          {activeEvents.length === 0 && (
            <span className="text-[11px] font-mono text-text-tertiary">
              No mission events yet — engine is building the first City Mission.
            </span>
          )}
          <AnimatePresence>
            {activeEvents.map((event, idx) => (
              <motion.div
                key={event.id}
                initial={{ opacity: 0, y: 10, scale: 0.9 }}
                animate={{ opacity: 1, y: 0, scale: 1 }}
                transition={{ duration: 0.4, type: 'spring' }}
                className="flex items-center gap-4 relative group"
              >
                {/* Connecting Line (except first) */}
                {idx > 0 && (
                  <motion.div 
                    initial={{ scaleX: 0 }}
                    animate={{ scaleX: 1 }}
                    transition={{ duration: 0.4 }}
                    className="absolute -left-8 top-1/2 w-8 h-px bg-gradient-to-r from-cyan-500/0 via-cyan-500/50 to-cyan-500/0 origin-left"
                  />
                )}

                <div className="flex flex-col items-center gap-1.5">
                  <div className={cn("w-6 h-6 rounded bg-bg-base border border-border-default flex items-center justify-center transition-all group-hover:border-white/20 shadow-el-1", event.color)}>
                    <event.icon size={12} />
                  </div>
                  <div className="flex flex-col items-center">
                    <span className="text-[9px] font-mono text-text-tertiary">{event.time}</span>
                    <span className="text-[10px] text-text-primary whitespace-nowrap opacity-80 group-hover:opacity-100 transition-opacity">
                      {event.text}
                    </span>
                  </div>
                </div>
              </motion.div>
            ))}
          </AnimatePresence>
        </div>
      </div>
    </div>
  )
}
