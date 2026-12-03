'use client';

import React from 'react';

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
    <header className="flex items-center justify-between px-4 md:px-6 py-3.5 bg-[#111318]/95 backdrop-blur-xl border-b border-[#2C3340] shrink-0 shadow-lg relative z-30">
      <div className="flex items-center space-x-3">
        <div>
          <h1 className="text-sm font-bold tracking-tight text-[#F1F3F5] flex items-center space-x-3">
            <span className="text-base font-extrabold tracking-tight text-[#F1F3F5]">MediAgent</span>
            <span className="hidden xl:inline-flex text-[11px] font-mono text-[#949CA9] bg-[#191D24] px-2.5 py-1 rounded-lg border border-[#2C3340]">Clinical Triage & Decision Support</span>
          </h1>
        </div>
      </div>

      <div className="flex items-center space-x-2 md:space-x-3">
        <div className="text-xs text-[#949CA9] hidden lg:flex items-center space-x-3 bg-[#191D24] px-3.5 py-1.5 rounded-xl border border-[#2C3340]">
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

        <button
          onClick={onOpenConfig}
          disabled={runStatus === 'running'}
          className="px-3 md:px-3.5 py-2 bg-[#191D24] hover:bg-[#202530] text-[#F1F3F5] rounded-xl text-xs font-medium transition-all border border-[#2C3340] hover:border-[#4A709C]/40 shadow-sm flex items-center space-x-2 cursor-pointer active:scale-95"
        >
          <svg className="w-4 h-4 text-[#4A709C] shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
          </svg>
          <span className="hidden sm:inline">Patient Intake</span>
          <span className="sm:hidden">Intake</span>
        </button>

        <button
          onClick={onStartRun}
          disabled={runStatus === 'running'}
          className={`px-3 md:px-4 py-2 rounded-xl text-xs font-medium transition-all shadow-sm flex items-center space-x-2 active:scale-95 ${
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
