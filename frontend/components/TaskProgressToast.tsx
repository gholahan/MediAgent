'use client';

import React from 'react';

interface TaskProgressToastProps {
  runStatus: string;
  events: any[];
}

export const TaskProgressToast: React.FC<TaskProgressToastProps> = ({ runStatus, events }) => {
  if (runStatus !== 'running' && runStatus !== 'starting') return null;

  const latestEvent = events[events.length - 1];
  const message = latestEvent?.message || 'Initializing Celery task & agent pipeline...';

  return (
    <div className="absolute bottom-6 left-1/2 -translate-x-1/2 bg-[#191D24]/95 backdrop-blur-xl border border-[#2C3340] rounded-xl px-4 py-3 shadow-lg flex items-center space-x-3 z-40 animate-in fade-in slide-in-from-bottom-4 duration-300 max-w-lg w-full mx-4">
      <div className="w-3.5 h-3.5 rounded-full border-2 border-[#4A709C] border-t-transparent animate-spin shrink-0" />
      <div className="flex-1 min-w-0">
        <div className="text-[10px] uppercase font-mono tracking-wider text-[#4A709C] font-bold mb-0.5 flex items-center justify-between">
          <span>Celery Task & Agent Pipeline</span>
          {latestEvent?.seq && <span className="text-[#949CA9] font-mono">#{latestEvent.seq}</span>}
        </div>
        <div className="text-xs text-[#F1F3F5] font-medium truncate font-mono">
          {message}
        </div>
      </div>
    </div>
  );
};
