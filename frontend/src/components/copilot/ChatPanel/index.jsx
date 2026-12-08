import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import {
  Send, Brain, Mic, Maximize2, MapPin, BarChart2, X
} from 'lucide-react'
import { cn, formatRelativeTime } from '@utils'
import { useCopilot } from '@features/copilot'

// =============================================
// AI COPILOT PANEL — Dashboard mini chat
// =============================================

function MessageBubble({ message }) {
  const isAssistant = message.role === 'assistant'

  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      className={cn('flex gap-2', isAssistant ? 'flex-row' : 'flex-row-reverse')}
    >
      {/* Avatar */}
      {isAssistant && (
        <div className="flex-shrink-0 w-6 h-6 rounded-full bg-gradient-to-br from-cyan-500 to-primary-500 flex items-center justify-center mt-1">
          <Brain size={11} className="text-white" />
        </div>
      )}

      {/* Bubble */}
      <div className={cn(
        'max-w-[85%] rounded-xl px-3 py-2',
        isAssistant
          ? 'bg-cyan-500/10 border border-cyan-500/20 text-text-primary'
          : 'bg-primary-500/15 border border-primary-500/25 text-text-primary'
      )}>
        {/* Content — handle bold markdown */}
        <div className="text-[12px] leading-relaxed whitespace-pre-line">
          {message.content.split(/(\*\*.*?\*\*)/g).map((part, i) => (
            part.startsWith('**') && part.endsWith('**')
              ? <strong key={i} className="font-semibold text-text-primary">{part.slice(2, -2)}</strong>
              : <span key={i} className="text-text-secondary">{part}</span>
          ))}
        </div>

        {/* Confidence badge */}
        {isAssistant && message.confidence && (
          <div className="flex items-center gap-1 mt-1.5 pt-1.5 border-t border-white/[0.06]">
            <span className="text-[9px] font-mono text-text-tertiary">AI Confidence:</span>
            <span className={cn(
              'text-[9px] font-mono font-semibold',
              message.confidence >= 90 ? 'text-emerald-400' : 'text-amber-400'
            )}>
              {message.confidence}%
            </span>
          </div>
        )}

        {/* Timestamp */}
        <div className="text-[9px] text-text-tertiary mt-1 text-right font-mono">
          {formatRelativeTime(message.timestamp)}
        </div>
      </div>
    </motion.div>
  )
}

// Thinking indicator
function ThinkingIndicator() {
  return (
    <div className="flex gap-2 items-start">
      <div className="flex-shrink-0 w-6 h-6 rounded-full bg-gradient-to-br from-cyan-500 to-primary-500 flex items-center justify-center">
        <Brain size={11} className="text-white" />
      </div>
      <div className="bg-cyan-500/10 border border-cyan-500/20 rounded-xl px-3 py-2.5">
        <div className="flex gap-1 items-center">
          {[0, 1, 2].map(i => (
            <motion.div
              key={i}
              className="w-1.5 h-1.5 rounded-full bg-cyan-400"
              animate={{ scale: [1, 1.4, 1], opacity: [0.4, 1, 0.4] }}
              transition={{ duration: 1, repeat: Infinity, delay: i * 0.2 }}
            />
          ))}
        </div>
      </div>
    </div>
  )
}

export default function AICopilotPanel({ compact = true }) {
  const {
    messages,
    input,
    setInput,
    isThinking,
    loadHistory,
    sendMessage,
  } = useCopilot()

  useEffect(() => {
    loadHistory()
  }, [])

  // Only questions the backend can actually answer, from junctions that exist.
  const SUGGESTED_QUERIES = [
    'Which junction is most congested?',
    'What are the queue lengths?',
    'Any incidents right now?',
    'Current signal timings',
  ]


  return (
    <div className="flex flex-col h-full bg-bg-elevated border border-white/[0.08] rounded-xl overflow-hidden">
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-3 border-b border-white/[0.08]">
        <div className="flex items-center gap-2">
          <div className="w-6 h-6 rounded-full bg-gradient-to-br from-cyan-500 to-primary-500 flex items-center justify-center">
            <Brain size={12} className="text-white" />
          </div>
          <div>
            <div className="text-[12px] font-semibold text-text-primary">AI Copilot</div>
            <div className="text-[9px] font-mono text-cyan-400">RULE-BASED · LIVE PIPELINE</div>
          </div>
        </div>
        <div className="flex items-center gap-1">
          <div className="w-1.5 h-1.5 rounded-full bg-cyan-500 animate-pulse" />
          <span className="text-[10px] font-mono text-cyan-400 ml-1">ACTIVE</span>
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto px-3 py-3 space-y-3 scroll-hidden">
        {messages.map(msg => (
          <MessageBubble key={msg.id} message={msg} />
        ))}
        {isThinking && <ThinkingIndicator />}
      </div>

      {/* Suggested queries (compact only) */}
      {compact && !isThinking && (
        <div className="px-3 pb-2 flex gap-1.5 flex-wrap">
          {SUGGESTED_QUERIES.slice(0, 2).map((q) => (
            <button
              key={q}
              onClick={() => sendMessage(q)}
              className="text-[10px] text-text-tertiary bg-white/[0.04] border border-white/[0.07] rounded-md px-2 py-1 hover:text-text-secondary hover:border-white/[0.12] hover:bg-white/[0.07] transition-all duration-150 truncate max-w-[160px]"
            >
              {q}
            </button>
          ))}
        </div>
      )}

      {/* Input */}
      <div className="px-3 pb-3">
        <div className="flex items-center gap-2 bg-bg-raised border border-white/[0.10] rounded-lg px-3 py-2 focus-within:border-primary-500/50 focus-within:shadow-focus-ring transition-all duration-200">
          <input
            type="text"
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && !e.shiftKey && sendMessage()}
            placeholder="Ask about traffic, signals, emissions..."
            className="flex-1 bg-transparent text-[12px] text-text-primary placeholder:text-text-tertiary outline-none"
            disabled={isThinking}
          />
          <div className="flex items-center gap-1.5 flex-shrink-0">
            <button className="text-text-tertiary hover:text-text-secondary transition-colors">
              <Mic size={13} />
            </button>
            <motion.button
              whileTap={{ scale: 0.9 }}
              onClick={() => sendMessage()}
              disabled={!input.trim() || isThinking}
              className="w-6 h-6 rounded-md bg-primary-500 flex items-center justify-center text-white disabled:opacity-40 disabled:cursor-not-allowed hover:bg-primary-400 transition-colors"
            >
              <Send size={11} />
            </motion.button>
          </div>
        </div>
      </div>
    </div>
  )
}

