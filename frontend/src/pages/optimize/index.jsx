// Optimize page — Signal optimization coming soon
import { motion } from 'framer-motion'
import { Zap, Construction } from 'lucide-react'

export default function Optimize() {
  return (
    <div className="flex h-full items-center justify-center">
      <motion.div
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0 }}
        className="flex flex-col items-center text-center max-w-md px-6"
      >
        <div className="w-16 h-16 rounded-2xl bg-primary-500/10 border border-primary-500/20 flex items-center justify-center mb-6">
          <Zap size={28} className="text-primary-400" />
        </div>
        <h1 className="text-heading-1 font-display font-bold text-text-primary mb-3">
          Signal Optimization
        </h1>
        <p className="text-body-m text-text-secondary mb-4 leading-relaxed">
          Dynamic signal timing control, green corridor management, and real-time override controls will appear here.
        </p>
        <div className="flex items-center gap-2 bg-bg-elevated border border-white/[0.08] rounded-lg px-4 py-2">
          <Construction size={13} className="text-amber-400" />
          <span className="text-[12px] font-mono text-amber-400">Coming in Phase 2</span>
        </div>
      </motion.div>
    </div>
  )
}
