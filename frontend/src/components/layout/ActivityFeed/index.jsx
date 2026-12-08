import React, { useState, useEffect } from 'react';
import { useSystemHealth } from '../../../hooks/useSystemHealth';
import { Camera, Zap, AlertTriangle, CheckCircle, Clock } from 'lucide-react';

const ICONS = {
  MISSION_CREATED: <Zap size={14} className="text-blue-400" />,
  CAMERA_UPDATED: <Camera size={14} className="text-emerald-400" />,
  OPTIMIZATION: <CheckCircle size={14} className="text-emerald-400" />,
  EMERGENCY: <AlertTriangle size={14} className="text-red-500" />
};

export const ActivityFeed = () => {
  const [events, setEvents] = useState([
    { id: 1, type: 'CAMERA_UPDATED', message: 'Camera 2 updated', time: new Date(Date.now() - 60000) },
    { id: 2, type: 'OPTIMIZATION', message: 'Prediction Complete', time: new Date(Date.now() - 50000) },
    { id: 3, type: 'OPTIMIZATION', message: 'Optimization Executed', time: new Date(Date.now() - 40000) },
    { id: 4, type: 'MISSION_CREATED', message: 'Green Wave Created', time: new Date(Date.now() - 30000) },
    { id: 5, type: 'MISSION_CREATED', message: 'Mission Generated', time: new Date(Date.now() - 20000) },
    { id: 6, type: 'OPTIMIZATION', message: 'Execution Successful', time: new Date(Date.now() - 10000) }
  ]);

  // Optionally listen to global events or React Query here to append events dynamically
  
  return (
    <div className="bg-slate-900 border border-slate-800 rounded-lg p-4">
      <h3 className="text-sm font-semibold text-slate-300 mb-4 flex items-center">
        <Clock size={16} className="mr-2" /> Live Activity Feed
      </h3>
      <div className="space-y-4 relative before:absolute before:inset-0 before:ml-2 before:-translate-x-px md:before:mx-auto md:before:translate-x-0 before:h-full before:w-0.5 before:bg-gradient-to-b before:from-transparent before:via-slate-700 before:to-transparent">
        {events.map((event, idx) => (
          <div key={event.id} className="relative flex items-center justify-between md:justify-normal md:odd:flex-row-reverse group is-active">
            <div className="flex items-center justify-center w-6 h-6 rounded-full border border-slate-700 bg-slate-800 text-slate-300 shrink-0 md:order-1 md:group-odd:-translate-x-1/2 md:group-even:translate-x-1/2 shadow">
              {ICONS[event.type]}
            </div>
            <div className="w-[calc(100%-2rem)] md:w-[calc(50%-1.5rem)] bg-slate-800/50 p-3 rounded border border-slate-700/50 shadow">
              <div className="flex items-center justify-between mb-1">
                <div className="text-xs font-semibold text-slate-200">{event.message}</div>
                <time className="text-[10px] font-mono text-slate-500">{event.time.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</time>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
