import { motion } from 'framer-motion'
import { BrainCircuit, Target, ShieldAlert, ArrowRight } from 'lucide-react'
import { OperationalPanel } from '@components/dashboard/OperationalPanel'
import { Card, CardHeader, CardBody } from '@components/common/Card'
import { Button } from '@components/common/Button'

// =============================================
// PAGE: /copilot — Operational Assistant
// =============================================

export default function Copilot() {
  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      className="flex flex-col h-full p-4 md:p-8 max-w-[1200px] mx-auto bg-bg-base"
    >
      {/* Header */}
      <div className="flex flex-col gap-1 mb-8 pb-4 border-b border-border-default/50">
        <div className="flex items-center gap-2">
          <div className="w-1.5 h-1.5 rounded-full bg-cyan-400 animate-pulse-slow shadow-glow-cyan" />
          <span className="text-[10px] font-mono text-cyan-400 tracking-[0.2em] uppercase">OPERATIONAL ASSISTANT</span>
        </div>
        <h1 className="text-2xl font-medium text-text-primary mt-1 tracking-wide">Mission Briefing</h1>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        
        {/* Left: Mission Briefs (The new AI) */}
        <div className="flex flex-col gap-6">
          <div className="text-[10px] font-mono text-text-tertiary tracking-widest uppercase mb-[-12px]">
            Active Intelligence Reports
          </div>
          
          <Card className="border-purple-500/20 shadow-glow-purple bg-purple-900/10">
            <CardHeader 
              title="MISSION BRIEF: J14 CONGESTION" 
              icon={BrainCircuit}
              action={<span className="text-[9px] font-mono text-purple-400 border border-purple-400/30 px-1.5 py-0.5 rounded">NEW</span>}
            />
            <CardBody className="flex flex-col gap-4">
              <div className="text-sm text-text-primary leading-relaxed font-light">
                AI detected abnormal flow reduction near University Circle leading to cascading delays on adjacent corridors.
              </div>
              
              <div className="grid grid-cols-2 gap-4">
                <div className="flex flex-col gap-1 p-3 bg-bg-base/50 rounded border border-white/[0.03]">
                  <span className="text-[9px] font-mono text-text-tertiary uppercase tracking-wider">Primary Cause</span>
                  <span className="text-xs text-text-secondary">Unplanned Metro Construction</span>
                </div>
                <div className="flex flex-col gap-1 p-3 bg-bg-base/50 rounded border border-white/[0.03]">
                  <span className="text-[9px] font-mono text-text-tertiary uppercase tracking-wider">AI Confidence</span>
                  <span className="text-xs font-mono text-emerald-400">92.4%</span>
                </div>
              </div>

              <div className="mt-2 p-4 bg-cyan-900/10 border border-cyan-500/20 rounded flex flex-col gap-3">
                <div className="text-[9px] font-mono text-cyan-400 uppercase tracking-widest flex items-center gap-2">
                  <Target size={12} /> Recommended Action
                </div>
                <div className="text-sm text-text-primary">Increase Signal B Phase by 17 seconds</div>
                <div className="flex items-center justify-between">
                  <div className="text-xs font-mono text-emerald-400">Expected Improvement: +23% Flow</div>
                  <Button variant="primary" size="sm" iconRight={<ArrowRight size={12} />}>
                    Run Simulation
                  </Button>
                </div>
              </div>
            </CardBody>
          </Card>

          <Card className="opacity-70 hover:opacity-100 transition-opacity">
            <CardHeader title="MISSION BRIEF: WEATHER ANOMALY" icon={ShieldAlert} />
            <CardBody>
              <div className="text-sm text-text-secondary leading-relaxed font-light mb-3">
                Incoming heavy rain predicted in South Zone within 45 minutes. Surface friction expected to drop by 18%.
              </div>
              <Button variant="outline" size="xs">Acknowledge</Button>
            </CardBody>
          </Card>
        </div>

        {/* Right: Operational Panels / Directives */}
        <div className="flex flex-col gap-6">
          <div className="text-[10px] font-mono text-text-tertiary tracking-widest uppercase mb-[-12px]">
            Pending Directives
          </div>
          
          <OperationalPanel 
            title="SYSTEM DIRECTIVE #402"
            actionName="Deploy Alternate Route Signs"
            actionValue="South Corridor"
            impacts={[
              { label: "Congestion", value: -12, unit: "%" },
              { label: "Travel Time", value: -4, unit: "m" },
              { label: "Compliance", value: 85, unit: "%" }
            ]}
          />
        </div>

      </div>
    </motion.div>
  )
}
