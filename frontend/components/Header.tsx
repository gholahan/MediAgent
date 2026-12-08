'use client';

import React from 'react';
import { UserPlus, Play } from 'lucide-react';
import { UserSettingsMenu } from '@/components/UserSettingsMenu';

interface HeaderProps {
  maxRounds: number;
  runStatus: string;
  onOpenConfig: () => void;
  onStartRun: () => void;
}

export const Header: React.FC<HeaderProps> = ({
  maxRounds,
  runStatus,
  onOpenConfig,
  onStartRun,
}) => {
  return (
    <header className="flex items-center justify-between px-6 py-3.5 bg-[#111318]/95 backdrop-blur-xl border-b border-[#2C3340] shrink-0 shadow-lg relative z-30">
      <div className="flex items-center space-x-4">
        <h1 className="text-base font-extrabold tracking-tight text-[#F1F3F5] flex items-center space-x-3">
          <span>MediAgent</span>
          <span className="hidden sm:inline-block text-[#2C3340]">/</span>
          <span className="text-xs font-mono font-medium text-[#949CA9] bg-[#191D24] px-2.5 py-1 rounded-lg border border-[#2C3340]">
            Clinical Triage
          </span>
        </h1>

        <div className="hidden lg:flex items-center space-x-3 text-xs text-[#949CA9] bg-[#191D24]/60 px-3.5 py-1.5 rounded-xl border border-[#2C3340]/60">
          <div className="flex items-center space-x-1.5">
            <span className="text-[#949CA9]">Discussion Rounds:</span>
            <span className="font-mono text-[#F1F3F5] font-semibold">{maxRounds}</span>
          </div>
          <span className="text-[#2C3340]">|</span>
          <div className="flex items-center space-x-1.5">
            <span className="text-[#949CA9]">Safety Stack:</span>
            <span className="font-mono text-[#468B63] font-semibold">NICE / NHS / OpenFDA</span>
          </div>
        </div>
      </div>

      <div className="flex items-center space-x-3">
        <button
          onClick={onOpenConfig}
          disabled={runStatus === 'running'}
          className="px-3.5 py-2 bg-[#191D24] hover:bg-[#202530] text-[#F1F3F5] rounded-xl text-xs font-medium transition-all border border-[#2C3340] hover:border-[#4A709C]/40 shadow-sm flex items-center space-x-2 cursor-pointer active:scale-95"
        >
          <UserPlus className="w-4 h-4 text-[#4A709C] shrink-0" />
          <span className="hidden sm:inline">Patient Intake</span>
          <span className="sm:hidden">Intake</span>
        </button>

        <button
          onClick={onStartRun}
          disabled={runStatus === 'running'}
          className={`px-4 py-2 rounded-xl text-xs font-medium transition-all shadow-sm flex items-center space-x-2 active:scale-95 ${
            runStatus === 'running'
              ? 'bg-[#191D24] text-[#949CA9] cursor-not-allowed border border-[#2C3340]'
              : 'bg-[#468B63] hover:bg-[#3B7A57] text-[#F1F3F5] border border-[#468B63]/50 cursor-pointer shadow-md'
          }`}
        >
          {runStatus === 'running' ? (
            <>
              <div className="w-3.5 h-3.5 border-2 border-[#949CA9] border-t-[#F1F3F5] rounded-full animate-spin shrink-0" />
              <span className="hidden sm:inline">Analyzing Symptoms...</span>
              <span className="sm:hidden">Analyzing...</span>
            </>
          ) : (
            <>
              <svg className="w-4 h-4 text-[#F1F3F5] shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M14.752 11.168l-3.197-2.132A1 1 0 0010 9.87v4.263a1 1 0 001.555.832l3.197-2.132a1 1 0 000-1.664z" />
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              <span className="hidden sm:inline">Run Clinical Triage</span>
              <span className="sm:hidden">Run</span>
            </>
          )}
        </button>
      </div>
    </header>
  );
};
