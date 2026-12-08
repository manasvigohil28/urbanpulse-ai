import { useState } from 'react'
import { motion } from 'framer-motion'
import { Settings as SettingsIcon, User, Bell, Shield, Database, Cpu, Link, ChevronRight } from 'lucide-react'
import { Button } from '@components/common/Button'
import { cn } from '@utils'

// =============================================
// SETTINGS PAGE
// =============================================

const SETTINGS_SECTIONS = [
  { id: 'profile',      label: 'User Profile',        icon: User,         desc: 'Manage your account and preferences' },
  { id: 'alerts',       label: 'Alert Configuration', icon: Bell,         desc: 'Customize alert rules and notification preferences' },
  { id: 'ai',           label: 'AI Model Settings',   icon: Cpu,          desc: 'Configure AI optimization parameters and model versions' },
  { id: 'network',      label: 'City Network',         icon: Database,     desc: 'Intersection and signal network configuration' },
  { id: 'security',     label: 'Security & Roles',    icon: Shield,       desc: 'User roles, permissions, and audit settings' },
  { id: 'integrations', label: 'Integrations',        icon: Link,         desc: 'Third-party APIs and data source connections' },
]

function ToggleRow({ label, desc, defaultChecked }) {
  const [checked, setChecked] = useState(defaultChecked)
  return (
    <div className="flex items-center justify-between py-3 border-b border-white/[0.04]">
      <div>
        <div className="text-[13px] font-medium text-text-primary">{label}</div>
        {desc && <div className="text-[11px] text-text-tertiary mt-0.5">{desc}</div>}
      </div>
      <button
        onClick={() => setChecked(v => !v)}
        className={cn('relative w-10 h-5 rounded-full transition-colors duration-200', checked ? 'bg-primary-500' : 'bg-white/[0.12]')}
      >
        <div className={cn('absolute top-0.5 w-4 h-4 rounded-full bg-white transition-transform duration-200 shadow-md', checked ? 'translate-x-5' : 'translate-x-0.5')} />
      </button>
    </div>
  )
}

function SliderRow({ label, desc, min, max, defaultValue, unit }) {
  const [value, setValue] = useState(defaultValue)
  return (
    <div className="py-3 border-b border-white/[0.04]">
      <div className="flex items-center justify-between mb-2">
        <div>
          <div className="text-[13px] font-medium text-text-primary">{label}</div>
          {desc && <div className="text-[11px] text-text-tertiary">{desc}</div>}
        </div>
        <span className="text-[13px] font-mono text-primary-400">{value}{unit}</span>
      </div>
      <input
        type="range" min={min} max={max} value={value}
        onChange={e => setValue(e.target.value)}
        className="w-full accent-primary-500"
      />
      <div className="flex justify-between text-[10px] font-mono text-text-tertiary mt-1">
        <span>{min}{unit}</span><span>{max}{unit}</span>
      </div>
    </div>
  )
}

export default function Settings() {
  const [activeSection, setActiveSection] = useState('ai')

  return (
    <div className="flex h-full">
      {/* Settings sidebar */}
      <div className="w-64 flex-shrink-0 border-r border-white/[0.08] bg-bg-subtle py-5">
        <div className="px-4 mb-4">
          <div className="text-[11px] font-mono text-text-tertiary uppercase tracking-wider">System Configuration</div>
        </div>
        <nav className="space-y-0.5 px-2">
          {SETTINGS_SECTIONS.map((s) => {
            const Icon = s.icon
            return (
              <button
                key={s.id}
                onClick={() => setActiveSection(s.id)}
                className={cn(
                  'w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-left transition-all duration-150',
                  activeSection === s.id
                    ? 'bg-primary-500/10 text-primary-400'
                    : 'text-text-secondary hover:text-text-primary hover:bg-white/[0.04]'
                )}
              >
                <Icon size={15} className={activeSection === s.id ? 'text-primary-400' : 'text-text-tertiary'} />
                <span className="text-[13px] font-medium">{s.label}</span>
              </button>
            )
          })}
        </nav>
      </div>

      {/* Settings content */}
      <div className="flex-1 overflow-y-auto p-8">
        <motion.div
          key={activeSection}
          initial={{ opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.2 }}
        >
          {activeSection === 'ai' && (
            <div className="max-w-2xl">
              <h2 className="text-heading-2 font-display font-bold text-text-primary mb-1">AI Model Configuration</h2>
              <p className="text-body-m text-text-secondary mb-6">Tune AI prediction and optimization parameters</p>

              <div className="bg-bg-elevated border border-white/[0.08] rounded-xl p-5 mb-4">
                <h3 className="text-[13px] font-semibold text-text-primary mb-1">Active Model</h3>
                <div className="flex items-center justify-between mb-4 pb-4 border-b border-white/[0.06]">
                  <div>
                    <div className="text-[14px] font-mono font-bold text-cyan-400">YOLO11n + ByteTrack</div>
                    <div className="text-[11px] text-text-tertiary mt-0.5">Ultralytics COCO weights · CPU inference · pretrained, not fine-tuned</div>
                  </div>
                  <span className="text-[10px] font-mono text-emerald-400 bg-emerald-500/10 border border-emerald-500/25 rounded px-2 py-1">ACTIVE</span>
                </div>
                <div className="grid grid-cols-3 gap-3 text-center">
                  {[
                    // Measured, or honestly absent. mAP requires a labelled
                    // dataset; see ai-engine/training/ for the pipeline that
                    // produces one. Until then this does not get a number.
                    { label: 'Accuracy', value: 'not measured', color: 'text-text-tertiary' },
                    { label: 'Latency',  value: '~850ms',       color: 'text-cyan-400' },
                    { label: 'Coverage', value: '4 junctions',  color: 'text-primary-400' },
                  ].map(m => (
                    <div key={m.label} className="bg-bg-raised rounded-lg p-3">
                      <div className={cn('text-lg font-display font-bold mono-num', m.color)}>{m.value}</div>
                      <div className="text-[10px] text-text-tertiary">{m.label}</div>
                    </div>
                  ))}
                </div>
              </div>

              <div className="bg-bg-elevated border border-white/[0.08] rounded-xl p-5 mb-4">
                <h3 className="text-[13px] font-semibold text-text-primary mb-3">Optimization Parameters</h3>
                <SliderRow label="Optimization Aggressiveness" desc="How boldly the AI adjusts signal timing" min={1} max={10} defaultValue={7} unit="" />
                <SliderRow label="Prediction Confidence Threshold" desc="Minimum confidence to trigger autonomous action" min={70} max={99} defaultValue={85} unit="%" />
                <SliderRow label="Anomaly Detection Sensitivity" desc="Sensitivity of CCTV anomaly detection AI" min={1} max={10} defaultValue={8} unit="" />
              </div>

              <div className="bg-bg-elevated border border-white/[0.08] rounded-xl p-5">
                <h3 className="text-[13px] font-semibold text-text-primary mb-3">Autonomous Controls</h3>
                <ToggleRow label="Autonomous Signal Optimization" desc="AI can apply signal timing changes without approval" defaultChecked={true} />
                <ToggleRow label="Auto Incident Detection" desc="AI automatically creates incidents from camera anomalies" defaultChecked={true} />
                <ToggleRow label="Predictive Alert Generation" desc="Generate alerts based on predicted (not actual) conditions" defaultChecked={true} />
                <ToggleRow label="Auto Briefing Generation" desc="Generate shift briefings automatically at shift start times" defaultChecked={true} />
              </div>

              <div className="flex justify-end gap-2 mt-6">
                <Button variant="ghost" size="md">Reset to Defaults</Button>
                <Button variant="primary" size="md">Save Configuration</Button>
              </div>
            </div>
          )}

          {activeSection !== 'ai' && (
            <div className="max-w-2xl flex flex-col items-center justify-center min-h-[400px] text-center">
              <SettingsIcon size={40} className="text-text-tertiary mb-4" />
              <div className="text-heading-3 font-semibold text-text-primary mb-2">
                {SETTINGS_SECTIONS.find(s => s.id === activeSection)?.label}
              </div>
              <div className="text-body-m text-text-tertiary">
                {SETTINGS_SECTIONS.find(s => s.id === activeSection)?.desc}
              </div>
              <div className="mt-6 text-[12px] font-mono text-text-tertiary bg-bg-elevated border border-white/[0.08] rounded-lg px-4 py-2">
                Section ready for backend integration
              </div>
            </div>
          )}
        </motion.div>
      </div>
    </div>
  )
}

