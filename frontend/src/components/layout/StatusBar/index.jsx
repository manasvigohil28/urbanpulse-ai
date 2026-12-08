import React from 'react';
import { useAIContext } from '../../../providers/AIProvider';
import { Activity, Server, Clock, Camera } from 'lucide-react';

export const StatusBar = () => {
  const { systemHealth, isOffline, isAiRunning, lastUpdate } = useAIContext();

  const getStatusColor = () => {
    if (isOffline) return 'text-red-500';
    if (isAiRunning) return 'text-emerald-400';
    return 'text-amber-400';
  };

  const getStatusText = () => {
    if (isOffline) return 'Backend Offline';
    if (isAiRunning) return 'AI Running';
    return 'AI Paused/Initializing';
  };

  const timeAgo = lastUpdate 
    ? Math.round((new Date() - lastUpdate) / 1000) 
    : 0;

  return (
    <div className="h-8 bg-slate-900 border-b border-slate-800 flex items-center justify-between px-4 text-xs font-mono text-slate-400 z-50 fixed top-0 w-full">
      <div className="flex items-center space-x-6">
        <div className={`flex items-center space-x-2 ${getStatusColor()} font-semibold`}>
          <div className={`w-2 h-2 rounded-full ${isOffline ? 'bg-red-500' : isAiRunning ? 'bg-emerald-400' : 'bg-amber-400'} ${isAiRunning && !isOffline ? 'animate-pulse' : ''}`} />
          <span>{getStatusText()}</span>
        </div>
        
        {isOffline ? (
          <span className="text-amber-500 flex items-center">
            <span className="mr-1">⚠</span> Showing Last Available Data
          </span>
        ) : (
          <>
            <div className="flex items-center space-x-1">
              <Activity size={14} className="text-slate-500" />
              <span>FPS: {systemHealth?.pipeline?.fps?.toFixed(2) ?? '--'}</span>
            </div>
            <div className="flex items-center space-x-1">
              <Clock size={14} className="text-slate-500" />
              <span>Latency: {systemHealth?.pipeline?.avg_latency_ms != null ? `${systemHealth.pipeline.avg_latency_ms}ms` : '--'}</span>
            </div>
            <div className="flex items-center space-x-1">
              <Camera size={14} className="text-slate-500" />
              <span>Cams: {systemHealth?.pipeline?.cameras ?? 0}</span>
            </div>
            <div className="flex items-center space-x-1">
              <Server size={14} className="text-slate-500" />
              <span>Pipeline: {systemHealth?.ai_engine || 'Unknown'}</span>
            </div>
            <div className="flex items-center space-x-1">
              <span>Cycle: {systemHealth?.pipeline?.cycle_id ?? 0}</span>
            </div>
          </>
        )}
      </div>

      <div className="flex items-center space-x-4">
        {lastUpdate && (
          <span>Updated {timeAgo}s ago</span>
        )}
        <span>v{systemHealth?.version || '0.1.0'}</span>
      </div>
    </div>
  );
};
