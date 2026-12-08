import { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Video, Activity, BrainCircuit, Zap, ArrowDown, Leaf } from 'lucide-react'
import { cn } from '@utils'

// =============================================
// MISSION TIMELINE — Visual story of AI actions
// =============================================

const STORY_EVENTS = [
  { id: 1, time: '09:30', text: 'Camera 7 detected congestion.', icon: Video, color: 'text-amber-400' },
  { id: 2, time: '09:31', text: 'AI estimated queue length.', icon: Activity, color: 'text-cyan-400' },
  { id: 3, time: '09:32', text: 'Prediction complete.', icon: BrainCircuit, color: 'text-purple-400' },
  { id: 4, time: '09:33', text: 'Signal optimized.', icon: Zap, color: 'text-emerald-400' },
  { id: 5, time: '09:34', text: 'Traffic flow improved.', icon: ArrowDown, color: 'text-blue-400' },
  { id: 6, time: '09:35', text: 'CO₂ emissions reduced.', icon: Leaf, color: 'text-emerald-400' },
]

export function MissionTimeline({ className }) {
  const [activeEvents, setActiveEvents] = useState(STORY_EVENTS.slice(0, 2))

  // Synthetic noise to progressively show the story over time for the demo
  useEffect(() => {
    let index = 2
    const timer = setInterval(() => {
      if (index < STORY_EVENTS.length) {
        setActiveEvents(prev => [...prev, STORY_EVENTS[index]])
        index++
      } else {
        // Reset loop for demo purposes, or keep it static.
        // We'll just stop after the story is told to prevent chaos.
        clearInterval(timer)
      }
    }, 6000)
    return () => clearInterval(timer)
  }, [])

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
