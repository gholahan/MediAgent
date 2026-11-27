'use client';

import React from 'react';
import { Handle, Position } from '@xyflow/react';

export const AgentNode = ({ data }: { data: any }) => {
  const { label, role, status, visitCount, activeTool, error } = data;

  // Intentional, mature colour direction
  let accentBorder = 'border-[#2C3340]';
  let badgeColor = 'bg-[#4A709C]/15 text-[#4A709C] border-[#4A709C]/30';
  let statusDot = 'bg-[#949CA9]';

  if (role === 'Primary Analyst' || role === 'primary_analyst') {
    accentBorder = status === 'active' ? 'border-[#468B63]' : 'border-[#2C3340]';
    badgeColor = 'bg-[#468B63]/15 text-[#468B63] border-[#468B63]/30';
    statusDot = status === 'active' ? 'bg-[#468B63] animate-pulse' : 'bg-[#468B63]';
  } else if (role === 'Differential Analyst' || role === 'differential_analyst') {
    accentBorder = status === 'active' ? 'border-[#B86B3E]' : 'border-[#2C3340]';
    badgeColor = 'bg-[#B86B3E]/15 text-[#B86B3E] border-[#B86B3E]/30';
    statusDot = status === 'active' ? 'bg-[#B86B3E] animate-pulse' : 'bg-[#B86B3E]';
  } else if (role === 'Arbitrator' || role === 'arbitrator') {
    accentBorder = status === 'active' ? 'border-[#C29B38]' : 'border-[#2C3340]';
    badgeColor = 'bg-[#C29B38]/15 text-[#C29B38] border-[#C29B38]/30';
    statusDot = status === 'active' ? 'bg-[#C29B38] animate-pulse' : 'bg-[#C29B38]';
  } else {
    badgeColor = 'bg-[#4A709C]/15 text-[#4A709C] border-[#4A709C]/30';
    statusDot = status === 'active' ? 'bg-[#4A709C] animate-pulse' : 'bg-[#4A709C]';
  }

  return (
    <div className={`px-4 py-3.5 rounded-xl bg-[#191D24] border ${accentBorder} text-[#F1F3F5] w-72 shadow-xl transition-all duration-200`}>
      <Handle type="target" position={Position.Top} className="!bg-[#949CA9] !w-2 !h-2 !border-2 !border-[#111318]" />

      <div className="flex items-center justify-between mb-2">
        <div className="flex items-center space-x-2">
          <span className={`w-2 h-2 rounded-full ${statusDot}`} />
          <span className={`px-2 py-0.5 rounded-md text-[10px] font-semibold uppercase tracking-wider border font-mono ${badgeColor}`}>
            {role}
          </span>
        </div>
        {visitCount > 0 && (
          <span className="px-2 py-0.5 text-[10px] font-mono bg-[#111318] text-[#949CA9] rounded border border-[#2C3340]">
            #{visitCount}
          </span>
        )}
      </div>

      <div className="text-xs text-[#F1F3F5] font-medium mb-2.5 leading-relaxed">{label}</div>

      {activeTool && (
        <div className="mt-2 p-2 bg-[#C29B38]/10 border border-[#C29B38]/30 rounded-lg text-[11px] text-[#C29B38] flex items-center justify-between font-mono">
          <div className="flex items-center space-x-2 truncate">
            <span className="w-1.5 h-1.5 rounded-full bg-[#C29B38]" />
            <span className="truncate font-semibold tracking-tight">Tool: {activeTool}</span>
          </div>
        </div>
      )}

      {error && (
        <div className="mt-2 p-2 bg-[#A84848]/15 border border-[#A84848]/30 rounded-lg text-[11px] text-[#A84848] truncate font-mono">
          Error: {error}
        </div>
      )}

      <Handle type="source" position={Position.Bottom} className="!bg-[#949CA9] !w-2 !h-2 !border-2 !border-[#111318]" />
    </div>
  );
};
