import React from 'react';
import { useMission } from '../../hooks/useMission';
import { Skeleton } from '../../components/common/Skeleton';
import { ShieldAlert, CheckCircle, Clock, GitBranch, ArrowRight, CornerDownRight, Activity } from 'lucide-react';

/**
 * The engine emits mission_brief as markdown. Split it into the parts the
 * page renders separately, so the raw "### ... **Primary Cause**: ..." text
 * never reaches the screen.
 */
function parseBrief(brief) {
  const lines = String(brief || '').split('\n').map((l) => l.trim()).filter(Boolean)
  const out = { cause: '', actions: [], results: [] }
  let section = null

  for (const line of lines) {
    const clean = line.replace(/^#+\s*/, '').replace(/\*\*/g, '')
    if (/^Primary Cause\s*:/i.test(clean)) {
      out.cause = clean.split(':').slice(1).join(':').trim()
      section = null
    } else if (/^Recommended Actions/i.test(clean)) {
      section = 'actions'
    } else if (/^Expected Results/i.test(clean)) {
      section = 'results'
    } else if (clean.startsWith('- ')) {
      const item = clean.slice(2).trim()
      if (section === 'actions') out.actions.push(item)
      else if (section === 'results') out.results.push(item)
    }
  }
  return out
}

export default function DecisionCenter() {
  const { data, isLoading, isError } = useMission();

  if (isLoading) {
    return (
      <div className="p-8 space-y-6">
        <Skeleton className="h-10 w-1/4" />
        <Skeleton className="h-64 w-full" />
      </div>
    );
  }

  if (isError) {
    return <div className="p-8 text-red-500">⚠ Error loading mission data.</div>;
  }

  const mission = data?.active_mission;
  const brief = parseBrief(mission?.mission_brief);

  if (!mission) {
    return (
      <div className="p-8 flex flex-col items-center justify-center h-[70vh] text-slate-500">
        <ShieldAlert size={48} className="mb-4 opacity-50" />
        <h2 className="text-xl font-light">No Active Mission</h2>
        <p className="mt-2 text-sm">The AI Engine has not generated any critical missions.</p>
      </div>
    );
  }

  return (
    <div className="p-8 max-w-7xl mx-auto">
      {/* HEADER */}
      <div className="flex items-center justify-between mb-8 pb-6 border-b border-slate-800">
        <div>
          <div className="flex items-center gap-3 mb-2">
            <h1 className="text-3xl font-bold text-slate-100 uppercase tracking-wide">
              {mission.metadata?.mission_id || 'UNKNOWN-MISSION'}
            </h1>
            <span className="px-3 py-1 bg-red-500/20 text-red-400 text-xs font-bold rounded uppercase tracking-widest border border-red-500/30">
              {mission.metadata?.priority_level || 'HIGH'}
            </span>
            <span className="px-3 py-1 bg-emerald-500/20 text-emerald-400 text-xs font-bold rounded uppercase tracking-widest border border-emerald-500/30">
              {mission.approval_status || 'AUTO'}
            </span>
          </div>
          <p className="text-slate-300 text-lg">{brief.cause || 'Mission active'}</p>

          {brief.results.length > 0 && (
            <div className="flex flex-wrap gap-2 mt-3">
              {brief.results.map((r) => (
                <span
                  key={r}
                  className="px-2.5 py-1 rounded bg-emerald-500/10 border border-emerald-500/25 text-emerald-300 text-xs font-mono"
                >
                  {r}
                </span>
              ))}
            </div>
          )}

          {brief.actions.length > 0 && (
            <ul className="mt-4 space-y-1.5">
              {brief.actions.map((a) => (
                <li key={a} className="flex gap-2 text-sm text-slate-400">
                  <span className="text-cyan-500/70 mt-0.5">&#9656;</span>
                  <span>{a}</span>
                </li>
              ))}
            </ul>
          )}
        </div>
        <div className="text-right">
          <div className="text-xs text-slate-500 uppercase tracking-widest mb-1">Mission State</div>
          <div className="text-2xl font-light text-cyan-400 flex items-center gap-2 justify-end">
            <Activity className="animate-pulse" /> {mission.metadata?.status || 'EXECUTING'}
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        
        {/* LEFT COLUMN: Reasoning & Timeline */}
        <div className="lg:col-span-1 space-y-8">
          
          <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 shadow-lg relative overflow-hidden">
            <div className="absolute top-0 left-0 w-1 h-full bg-indigo-500"></div>
            <h2 className="text-lg font-semibold text-slate-200 mb-6 flex items-center gap-2">
              <GitBranch size={18} className="text-indigo-400" /> Reasoning Tree
            </h2>
            <div className="space-y-4">
              {mission.reasoning_tree?.map((node, i) => (
                <div key={i} className="flex gap-3">
                  <div className="mt-1"><CheckCircle size={14} className="text-emerald-500"/></div>
                  <div>
                    <div className="text-sm text-slate-300 font-medium">{node.source}</div>
                    <div className="text-xs text-slate-500">{node.logic}</div>
                  </div>
                </div>
              )) || (
                <div className="text-slate-500 text-sm">No reasoning nodes available.</div>
              )}
            </div>
          </div>

          <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 shadow-lg relative overflow-hidden">
             <div className="absolute top-0 left-0 w-1 h-full bg-cyan-500"></div>
             <h2 className="text-lg font-semibold text-slate-200 mb-6 flex items-center gap-2">
              <Clock size={18} className="text-cyan-400" /> Execution Timeline
            </h2>
            <div className="space-y-4 font-mono text-sm">
              <div className="flex justify-between items-center text-slate-300">
                <span>T-00:00</span>
                <span className="text-emerald-400">Mission Init</span>
              </div>
              <div className="flex justify-between items-center text-slate-400">
                <span>T+00:05</span>
                <span>Signal Preempt Sent</span>
              </div>
              <div className="flex justify-between items-center text-slate-500 opacity-50">
                <span>T+00:45</span>
                <span>Vehicle Clears Zone</span>
              </div>
              <div className="flex justify-between items-center text-slate-500 opacity-50">
                <span>T+01:30</span>
                <span>Normalcy Restored</span>
              </div>
            </div>
          </div>
          
        </div>

        {/* RIGHT COLUMN: Execution & Impact */}
        <div className="lg:col-span-2 space-y-8">
          
          <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 shadow-lg">
            <h2 className="text-lg font-semibold text-slate-200 mb-6">Execution Plan</h2>
            <div className="bg-slate-950 rounded-lg p-5 border border-slate-800 font-mono text-sm text-slate-300 space-y-2">
              <div><span className="text-emerald-400">TARGET:</span> Smart City Zone</div>
              <div><span className="text-cyan-400">ACTIONS:</span></div>
              {mission.execution_plan?.map((step, i) => (
                <div key={i} className="pl-4 flex items-center gap-2">
                  <ArrowRight size={14}/> {step.action} at {step.target_intersection}
                </div>
              )) || (
                <div className="pl-4 text-slate-500">No execution steps planned.</div>
              )}
            </div>
          </div>

          <div className="grid grid-cols-2 gap-6">
            <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 shadow-lg">
              <h2 className="text-sm font-semibold text-slate-400 uppercase tracking-wider mb-4">Expected Impact</h2>
              <div className="space-y-4">
                <div>
                  <div className="text-2xl text-emerald-400 font-light">-{mission.expected_impact?.delay_reduction_pct || 0}%</div>
                  <div className="text-xs text-slate-500 uppercase">Delay Reduction</div>
                </div>
                <div>
                  <div className="text-2xl text-amber-400 font-light">-{mission.expected_impact?.co2_reduction_pct || 0}%</div>
                  <div className="text-xs text-slate-500 uppercase">CO2 Emissions Reduction</div>
                </div>
              </div>
            </div>

            <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 shadow-lg">
              <h2 className="text-sm font-semibold text-slate-400 uppercase tracking-wider mb-4">Rollback Plan</h2>
              <div className="space-y-2 text-sm text-slate-300">
                <div className="flex items-start gap-2">
                  <CornerDownRight size={16} className="text-slate-500 mt-0.5" />
                  Restore standard timing matrix upon vehicle exit (Zone 4)
                </div>
                <div className="flex items-start gap-2">
                  <CornerDownRight size={16} className="text-slate-500 mt-0.5" />
                  Inject +5s recovery phases to East-West traffic
                </div>
              </div>
            </div>
          </div>

          {/* ACTION BAR */}
          <div className="flex gap-4 pt-4">
            <button className="flex-1 bg-emerald-500 hover:bg-emerald-400 text-slate-900 font-bold py-3 rounded shadow transition-colors">
              Approve Mission
            </button>
            <button className="flex-1 bg-slate-800 hover:bg-slate-700 text-slate-200 font-medium py-3 rounded border border-slate-700 transition-colors">
              Modify Parameters
            </button>
            <button className="flex-1 bg-red-500/10 hover:bg-red-500/20 text-red-500 font-medium py-3 rounded border border-red-500/30 transition-colors">
              Reject / Abort
            </button>
          </div>

        </div>
      </div>
    </div>
  );
}
