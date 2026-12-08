import { useState } from 'react'
import { motion } from 'framer-motion'
import { FlaskConical, Play, ChevronRight, CheckCircle2, Loader2, BarChart3 } from 'lucide-react'
import { Button } from '@components/common/Button'
import { cn } from '@utils'
import {
  BarChart, Bar, LineChart, Line, ResponsiveContainer,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend
} from 'recharts'

// =============================================
// SIMULATION PAGE
// =============================================

const SCENARIO_TYPES = [
  { id: 'infrastructure', label: 'Infrastructure Change', desc: 'Model new roads, bridges, or lane modifications', icon: '🏗️' },
  { id: 'event',          label: 'Event Simulation',      desc: 'Model traffic impact of concerts, matches, or rallies', icon: '🎯' },
  { id: 'policy',         label: 'Policy Test',           desc: 'Test congestion pricing, bus lanes, or pedestrian zones', icon: '📋' },
  { id: 'emergency',      label: 'Emergency Response',    desc: 'Simulate disaster or major incident scenarios', icon: '🚨' },
]

const SAVED_SCENARIOS = [
  { id: 's1', name: 'Bus-Only Lane — MG Road',        type: 'policy',    status: 'complete', iterations: 500, co2Impact: '-18%', delayImpact: '-12%', date: '2 days ago' },
  { id: 's2', name: 'Metro Phase 3 Corridor Impact',  type: 'infrastructure', status: 'complete', iterations: 1000, co2Impact: '-34%', delayImpact: '-28%', date: '1 week ago' },
  { id: 's3', name: 'Wankhede Match — Evening Rush',  type: 'event',     status: 'complete', iterations: 250, co2Impact: '+22%', delayImpact: '+41%', date: '3 days ago' },
]

const SIM_RESULT_DATA = [
  { scenario: 'Baseline', delay: 18, throughput: 5200, co2: 42 },
  { scenario: 'Bus Lane',  delay: 15, throughput: 5800, co2: 34 },
  { scenario: 'Signal Opt',delay: 12, throughput: 6100, co2: 28 },
  { scenario: 'Combined',  delay: 10, throughput: 6500, co2: 22 },
]

const WIZARD_STEPS = ['Scenario Type', 'Parameters', 'Configure AI', 'Run & Results']

export default function Simulation() {
  const [activeStep, setActiveStep] = useState(0)
  const [selectedScenario, setSelectedScenario] = useState(null)
  const [isRunning, setIsRunning] = useState(false)
  const [showResults, setShowResults] = useState(false)

  const runSimulation = () => {
    setIsRunning(true)
    setTimeout(() => { setIsRunning(false); setShowResults(true) }, 3000)
  }

  return (
    <div className="p-6 max-w-[1600px] mx-auto">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-heading-1 font-display font-bold text-text-primary">Scenario Simulation</h1>
          <span className="inline-flex items-center gap-1.5 mt-2 px-2 py-0.5 rounded bg-amber-500/10 border border-amber-500/25 text-amber-400 text-[10px] font-mono uppercase tracking-wider">
            Sample data - not yet wired to the AI engine
          </span>
          <p className="text-body-m text-text-secondary mt-1">
            Monte Carlo traffic simulation engine · AI-ranked outcomes
          </p>
        </div>
        <div className="flex items-center gap-2 text-[11px] font-mono text-text-tertiary bg-bg-elevated border border-white/[0.08] rounded-lg px-3 py-2">
          <FlaskConical size={12} className="text-violet-400" />
          <span>Simulation Engine v2.4 — Ready</span>
        </div>
      </div>

      <div className="grid grid-cols-12 gap-5">
        {/* Left: Scenario builder */}
        <div className="col-span-12 lg:col-span-7 space-y-4">
          {/* Wizard steps */}
          <div className="bg-bg-elevated border border-white/[0.08] rounded-xl p-5">
            {/* Step indicator */}
            <div className="flex items-center gap-0 mb-6 relative">
              {WIZARD_STEPS.map((step, i) => (
                <div key={i} className="flex-1 flex items-center">
                  <div className="flex flex-col items-center gap-1.5 relative z-10">
                    <div className={cn(
                      'w-7 h-7 rounded-full flex items-center justify-center text-[11px] font-bold transition-all',
                      i < activeStep  ? 'bg-primary-500 text-white' :
                      i === activeStep ? 'bg-primary-500/20 border-2 border-primary-500 text-primary-400' :
                      'bg-white/[0.05] border border-white/[0.10] text-text-tertiary'
                    )}>
                      {i < activeStep ? <CheckCircle2 size={12} /> : i + 1}
                    </div>
                    <span className={cn(
                      'text-[10px] font-medium whitespace-nowrap',
                      i === activeStep ? 'text-primary-400' : 'text-text-tertiary'
                    )}>
                      {step}
                    </span>
                  </div>
                  {i < WIZARD_STEPS.length - 1 && (
                    <div className={cn(
                      'flex-1 h-px mx-2 transition-colors',
                      i < activeStep ? 'bg-primary-500' : 'bg-white/[0.08]'
                    )} />
                  )}
                </div>
              ))}
            </div>

            {/* Step 0: Scenario type selection */}
            {activeStep === 0 && (
              <div className="grid grid-cols-2 gap-3">
                {SCENARIO_TYPES.map((type) => (
                  <motion.button
                    key={type.id}
                    whileHover={{ scale: 1.02 }}
                    whileTap={{ scale: 0.98 }}
                    onClick={() => setSelectedScenario(type.id)}
                    className={cn(
                      'text-left p-4 rounded-xl border transition-all duration-200',
                      selectedScenario === type.id
                        ? 'border-primary-500/50 bg-primary-500/10 shadow-glow-blue'
                        : 'border-white/[0.08] bg-bg-raised hover:border-white/20'
                    )}
                  >
                    <div className="text-2xl mb-2">{type.icon}</div>
                    <div className="text-[13px] font-semibold text-text-primary mb-1">{type.label}</div>
                    <div className="text-[11px] text-text-tertiary leading-snug">{type.desc}</div>
                  </motion.button>
                ))}
              </div>
            )}

            {/* Step 1: Parameters */}
            {activeStep === 1 && (
              <div className="space-y-4">
                {[
                  { label: 'Simulation Date', type: 'date', value: '2026-07-20' },
                  { label: 'Time Horizon', type: 'select', options: ['15 minutes', '30 minutes', '1 hour', '4 hours', '24 hours'] },
                  { label: 'Affected Zone', type: 'text', value: 'Western Express Highway — Andheri to Borivali' },
                  { label: 'Iterations (Monte Carlo)', type: 'number', value: '500' },
                ].map((field) => (
                  <div key={field.label}>
                    <label className="block text-[11px] font-medium text-text-secondary mb-1.5">{field.label}</label>
                    {field.type === 'select' ? (
                      <select className="w-full bg-bg-raised border border-white/[0.10] rounded-lg px-3 py-2 text-[13px] text-text-primary outline-none focus:border-primary-500/50">
                        {field.options.map(o => <option key={o}>{o}</option>)}
                      </select>
                    ) : (
                      <input
                        type={field.type}
                        defaultValue={field.value}
                        className="w-full bg-bg-raised border border-white/[0.10] rounded-lg px-3 py-2 text-[13px] text-text-primary outline-none focus:border-primary-500/50 transition-colors"
                      />
                    )}
                  </div>
                ))}
              </div>
            )}

            {/* Step 2: AI config */}
            {activeStep === 2 && (
              <div className="space-y-4">
                <div>
                  <label className="block text-[11px] font-medium text-text-secondary mb-2">Optimization Mode</label>
                  <div className="grid grid-cols-3 gap-2">
                    {['Conservative', 'Balanced', 'Aggressive'].map((m, i) => (
                      <button key={m} className={cn(
                        'py-2.5 px-3 rounded-lg border text-[12px] font-medium transition-all',
                        i === 1
                          ? 'bg-primary-500/15 border-primary-500/40 text-primary-400'
                          : 'bg-white/[0.03] border-white/[0.08] text-text-tertiary hover:border-white/20'
                      )}>
                        {m}
                      </button>
                    ))}
                  </div>
                </div>
                <div>
                  <label className="block text-[11px] font-medium text-text-secondary mb-2">AI Confidence Threshold</label>
                  <input type="range" min="70" max="99" defaultValue="85" className="w-full accent-primary-500" />
                  <div className="flex justify-between text-[10px] font-mono text-text-tertiary mt-1">
                    <span>70%</span><span className="text-primary-400 font-semibold">85%</span><span>99%</span>
                  </div>
                </div>
              </div>
            )}

            {/* Step 3: Run */}
            {activeStep === 3 && (
              <div className="flex flex-col items-center gap-4 py-4">
                {isRunning ? (
                  <>
                    <Loader2 size={40} className="text-violet-400 animate-spin" />
                    <div className="text-center">
                      <div className="text-[14px] font-semibold text-text-primary">Running 500 iterations...</div>
                      <div className="text-[12px] text-text-tertiary mt-1">Monte Carlo Engine processing</div>
                    </div>
                    <div className="w-full bg-white/[0.05] rounded-full h-1.5 overflow-hidden">
                      <motion.div
                        className="h-full bg-violet-500 rounded-full"
                        animate={{ width: ['0%', '100%'] }}
                        transition={{ duration: 3, ease: 'linear' }}
                      />
                    </div>
                  </>
                ) : showResults ? (
                  <div className="w-full text-center space-y-3">
                    <CheckCircle2 size={36} className="text-emerald-400 mx-auto" />
                    <div className="text-[14px] font-semibold text-text-primary">Simulation Complete</div>
                    <div className="text-[12px] text-text-tertiary">500 scenarios processed · AI ranked results ready</div>
                  </div>
                ) : (
                  <div className="text-center space-y-3">
                    <FlaskConical size={36} className="text-violet-400 mx-auto" />
                    <div className="text-[14px] font-semibold text-text-primary">Ready to run</div>
                    <div className="text-[12px] text-text-tertiary">500 Monte Carlo iterations · ~45 seconds</div>
                    <Button variant="primary" size="lg" icon={<Play size={15} />} onClick={runSimulation}>
                      Run Simulation
                    </Button>
                  </div>
                )}
              </div>
            )}

            {/* Navigation */}
            <div className="flex justify-between mt-6 pt-4 border-t border-white/[0.06]">
              <Button variant="ghost" size="sm" onClick={() => setActiveStep(v => Math.max(0, v-1))} disabled={activeStep === 0}>
                ← Back
              </Button>
              <Button variant="primary" size="sm" onClick={() => setActiveStep(v => Math.min(3, v+1))} disabled={activeStep === 3}>
                {activeStep === 2 ? 'Proceed to Run' : 'Next →'}
              </Button>
            </div>
          </div>

          {/* Results comparison chart */}
          {showResults && (
            <motion.div
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              className="bg-bg-elevated border border-white/[0.08] rounded-xl p-5"
            >
              <div className="text-[14px] font-semibold text-text-primary mb-4">Simulation Results — Scenario Comparison</div>
              <ResponsiveContainer width="100%" height={220}>
                <BarChart data={SIM_RESULT_DATA} margin={{ top: 5, right: 5, left: -20, bottom: 5 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.04)" vertical={false} />
                  <XAxis dataKey="scenario" tick={{ fill: '#8B91B5', fontSize: 10 }} axisLine={false} tickLine={false} />
                  <YAxis tick={{ fill: '#545880', fontSize: 10 }} axisLine={false} tickLine={false} />
                  <Tooltip contentStyle={{ background: '#1C2030', border: '1px solid rgba(255,255,255,0.10)', borderRadius: 8, fontSize: 10, color: '#F0F2FF' }} />
                  <Legend wrapperStyle={{ fontSize: 10, color: '#8B91B5' }} />
                  <Bar dataKey="delay"      fill="#EF4444" fillOpacity={0.75} radius={[3,3,0,0]} name="Avg Delay (min)" />
                  <Bar dataKey="throughput" fill="#0072F5" fillOpacity={0.75} radius={[3,3,0,0]} name="Throughput (veh/hr)" />
                </BarChart>
              </ResponsiveContainer>
            </motion.div>
          )}
        </div>

        {/* Right: Saved scenarios */}
        <div className="col-span-12 lg:col-span-5 space-y-4">
          <div className="bg-bg-elevated border border-white/[0.08] rounded-xl overflow-hidden">
            <div className="px-5 py-4 border-b border-white/[0.06]">
              <div className="text-[14px] font-semibold text-text-primary">Saved Scenarios</div>
              <div className="text-[11px] text-text-tertiary mt-0.5">{SAVED_SCENARIOS.length} completed scenarios</div>
            </div>
            <div className="divide-y divide-white/[0.04]">
              {SAVED_SCENARIOS.map((s, i) => (
                <motion.div
                  key={s.id}
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  transition={{ delay: i * 0.1 }}
                  className="p-4 hover:bg-white/[0.025] transition-colors cursor-pointer"
                >
                  <div className="flex items-start justify-between gap-2 mb-2">
                    <div className="text-[13px] font-medium text-text-primary">{s.name}</div>
                    <span className="text-[10px] font-mono text-violet-400 bg-violet-500/10 border border-violet-500/25 rounded px-1.5 py-0.5 capitalize flex-shrink-0">
                      {s.type}
                    </span>
                  </div>
                  <div className="flex items-center gap-4 text-[11px]">
                    <span className="font-mono text-text-tertiary">{s.iterations} iterations</span>
                    <span className={s.delayImpact.startsWith('-') ? 'text-emerald-400 font-mono' : 'text-red-400 font-mono'}>
                      Delay: {s.delayImpact}
                    </span>
                    <span className={s.co2Impact.startsWith('-') ? 'text-emerald-400 font-mono' : 'text-red-400 font-mono'}>
                      CO₂: {s.co2Impact}
                    </span>
                  </div>
                  <div className="text-[10px] text-text-tertiary mt-1 font-mono">{s.date}</div>
                </motion.div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

