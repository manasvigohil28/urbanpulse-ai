import { motion } from 'framer-motion'
import { Zap, ArrowRight, Activity, CloudSun } from 'lucide-react'
import { cn } from '@utils'
import { Card, CardHeader, CardBody, CardFooter } from '../common/Card'
import { Button } from '../common/Button'
import { TrendBadge } from '../common/Badge'

// =============================================
// OPERATIONAL PANEL — Actionable AI Recommendations
// =============================================

export function OperationalPanel({ 
  title = "RECOMMENDED ACTION", 
  actionName = "Increase North Green Phase",
  actionValue = "+18 seconds",
  impacts = [
    { label: "Wait Time", value: -22, unit: "%" },
    { label: "CO₂", value: -14, unit: "%" },
    { label: "Queue Length", value: -31, unit: "%" }
  ],
  onApply,
  className 
}) {
  return (
    <Card className={cn('flex flex-col border-cyan-500/30 bg-bg-elevated/90 backdrop-blur-md', className)}>
      <CardHeader 
        title={title} 
        icon={Zap} 
        className="pb-2 border-b border-white/[0.04]"
      />
      
      <CardBody className="pt-4 pb-2 flex-1 flex flex-col gap-4">
        {/* The Action */}
        <div className="flex flex-col gap-1">
          <div className="text-[13px] text-text-primary font-medium tracking-wide">
            {actionName}
          </div>
          <div className="text-xl font-mono font-light text-cyan-400">
            {actionValue}
          </div>
        </div>

        {/* Expected Impact */}
        <div className="flex flex-col gap-2 mt-auto">
          <div className="text-[9px] font-mono text-text-tertiary uppercase tracking-widest">
            Expected Impact
          </div>
          <div className="grid grid-cols-3 gap-2">
            {impacts.map((impact, idx) => (
              <div key={idx} className="flex flex-col gap-1 p-2 rounded bg-bg-base/50 border border-white/[0.03]">
                <span className="text-[9px] text-text-secondary truncate">{impact.label}</span>
                <TrendBadge value={impact.value} unit={impact.unit} />
              </div>
            ))}
          </div>
        </div>
      </CardBody>

      <CardFooter className="pt-3 pb-3 flex justify-between items-center bg-cyan-500/[0.02]">
        <div className="text-[10px] font-mono text-text-tertiary flex items-center gap-1.5">
          <div className="w-1.5 h-1.5 rounded-full bg-cyan-400 animate-pulse-slow shadow-glow-cyan" />
          AI Confidence: 94%
        </div>
        <Button 
          variant="primary" 
          size="sm"
          iconRight={<ArrowRight size={12} />}
          onClick={onApply}
          className="shadow-[0_0_10px_rgba(0,229,255,0.2)]"
        >
          Apply Strategy
        </Button>
      </CardFooter>
    </Card>
  )
}
