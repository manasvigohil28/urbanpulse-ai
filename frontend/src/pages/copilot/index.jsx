import { motion } from 'framer-motion'
import { Info } from 'lucide-react'
import AICopilotPanel from '@components/copilot/ChatPanel'

// =============================================
// PAGE: /copilot — Operational Assistant
//
// This page previously rendered a hardcoded mission brief: an invented
// incident at "University Circle" caused by "Unplanned Metro Construction",
// with a 92.4% confidence figure and a "+23% Flow" improvement -- none of it
// from the backend, none of it true. It now renders the real chat panel,
// which queries live pipeline state.
// =============================================

export default function Copilot() {
  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      className="flex flex-col h-full p-4 md:p-8 max-w-[1100px] mx-auto bg-bg-base"
    >
      {/* Header */}
      <div className="flex flex-col gap-1 mb-4 pb-4 border-b border-border-default/50">
        <div className="flex items-center gap-2">
          <div className="w-1.5 h-1.5 rounded-full bg-cyan-400 animate-pulse-slow shadow-glow-cyan" />
          <span className="text-[10px] font-mono text-cyan-400 tracking-[0.2em] uppercase">
            Operational Assistant
          </span>
        </div>
        <h1 className="text-2xl font-medium text-text-primary mt-1 tracking-wide">
          Ask the Pipeline
        </h1>
      </div>

      {/* What this is, stated plainly rather than implied. */}
      <div className="flex items-start gap-2.5 mb-6 px-3.5 py-2.5 rounded-lg
                      bg-amber-500/[0.07] border border-amber-500/20">
        <Info size={14} className="text-amber-400 mt-0.5 shrink-0" />
        <p className="text-[11px] leading-relaxed text-amber-200/80">
          <span className="font-semibold text-amber-300">Rule-based assistant, not a language model.</span>{' '}
          This answers by looking up live values from the running AI pipeline — vehicle counts,
          speeds, queues, incidents, signal recommendations. It does not generate text and has no
          general knowledge. Questions outside what the pipeline measures get an honest refusal
          rather than a guess.
        </p>
      </div>

      <div className="flex-1 min-h-[460px]">
        <AICopilotPanel compact={false} />
      </div>
    </motion.div>
  )
}
