'use client';

import React from 'react';
import ReactMarkdown from 'react-markdown';

interface TriageReportModalProps {
  triageResult: any;
  onClose: () => void;
}

export const TriageReportModal: React.FC<TriageReportModalProps> = ({
  triageResult,
  onClose,
}) => {
  if (!triageResult) return null;

  return (
    <div className="absolute inset-x-6 bottom-6 md:inset-x-auto md:right-8 md:bottom-8 z-40 bg-[#191D24]/95 border border-[#2C3340] rounded-2xl p-6 md:w-145 shadow-2xl backdrop-blur-xl animate-in fade-in slide-in-from-bottom-6 duration-300 max-h-[80vh] overflow-y-auto custom-scrollbar">
      <div className="flex items-center justify-between border-b border-[#2C3340] pb-4 mb-4">
        <div className="flex items-center space-x-3">
          <div className="w-2.5 h-2.5 rounded-full bg-[#468B63]" />
          <h2 className="text-xs font-bold uppercase tracking-wider text-[#F1F3F5] font-mono">Verified Clinical Triage Report</h2>
        </div>
        <button
          onClick={onClose}
          className="w-7 h-7 rounded-lg bg-[#202530] hover:bg-[#2C3340] text-[#949CA9] hover:text-[#F1F3F5] flex items-center justify-center transition-colors cursor-pointer text-xs font-mono"
        >
          ✕
        </button>
      </div>

      <div className="space-y-4">
        {/* Urgency Badge Header */}
        <div className="flex items-center justify-between bg-[#111318] p-4 rounded-xl border border-[#2C3340]">
          <div>
            <span className="text-[11px] font-semibold text-[#949CA9] uppercase tracking-wider block mb-1">Urgency Determination</span>
            <span className={`inline-flex items-center px-3 py-1 rounded-lg text-xs font-bold uppercase tracking-widest border ${
              triageResult.urgency_level === 'emergency' ? 'bg-[#A84848]/15 text-[#A84848] border-[#A84848]/30' :
              triageResult.urgency_level === 'urgent' ? 'bg-[#B86B3E]/15 text-[#B86B3E] border-[#B86B3E]/30' :
              'bg-[#468B63]/15 text-[#468B63] border-[#468B63]/30'
            }`}>
              {triageResult.urgency_level}
            </span>
          </div>
          <div className="text-right">
            <span className="text-[11px] font-semibold text-[#949CA9] uppercase tracking-wider block mb-1">Discussion Rounds</span>
            <span className="font-mono text-[#F1F3F5] font-bold text-xs bg-[#202530] px-3 py-1 rounded-lg border border-[#2C3340]">
              {triageResult.discussion_rounds} Rounds
            </span>
          </div>
        </div>

        {/* Consensus Summary */}
        <div>
          <h3 className="text-xs font-bold uppercase tracking-wider text-[#949CA9] mb-1.5">Consensus Summary</h3>
          <p className="text-xs text-[#F1F3F5] leading-relaxed bg-[#111318] p-3.5 rounded-xl border border-[#2C3340]">
            {triageResult.consensus_summary}
          </p>
        </div>

        {/* Conversational Chat Response / Clinical Consultation (Rendered with ReactMarkdown) */}
        {triageResult.chat_response && (
          <div>
            <h3 className="text-xs font-bold uppercase tracking-wider text-[#949CA9] mb-1.5">Clinical Consultation Summary</h3>
            <div className="text-xs text-[#F1F3F5] leading-relaxed bg-[#111318] p-3.5 rounded-xl border border-[#2C3340] space-y-2 [&_p]:mb-2 [&_strong]:text-[#F1F3F5] [&_strong]:font-bold [&_ul]:list-disc [&_ul]:pl-4 [&_ol]:list-decimal [&_ol]:pl-4 [&_h1]:text-sm [&_h1]:font-bold [&_h2]:text-xs [&_h2]:font-bold [&_h3]:text-xs [&_h3]:font-semibold">
              <ReactMarkdown>{triageResult.chat_response}</ReactMarkdown>
            </div>
          </div>
        )}

        {/* Primary Assessment */}
        <div>
          <h3 className="text-xs font-bold uppercase tracking-wider text-[#949CA9] mb-1.5">Primary Clinical Assessment</h3>
          <div className="bg-[#111318] p-3.5 rounded-xl border border-[#2C3340] space-y-1.5">
            <div className="flex items-center justify-between text-xs font-semibold">
              <span className="text-[#F1F3F5]">{triageResult.primary_assessment?.condition}</span>
              <span className="font-mono text-[#468B63]">Confidence: {(triageResult.primary_assessment?.confidence * 100).toFixed(0)}%</span>
            </div>
            <p className="text-xs text-[#949CA9] leading-relaxed">{triageResult.primary_assessment?.summary}</p>
          </div>
        </div>

        {/* Recommended Actions */}
        <div>
          <h3 className="text-xs font-bold uppercase tracking-wider text-[#949CA9] mb-1.5">Recommended Care Pathway</h3>
          <ul className="space-y-1.5 bg-[#111318] p-3.5 rounded-xl border border-[#2C3340]">
            {triageResult.recommended_actions?.map((action: string, idx: number) => (
              <li key={idx} className="text-xs text-[#F1F3F5] flex items-start space-x-2">
                <span className="text-[#468B63] font-bold">•</span>
                <span>{action}</span>
              </li>
            ))}
          </ul>
        </div>

        {/* Mandatory Safety Disclaimer */}
        <div className="p-3.5 bg-[#B86B3E]/10 border border-[#B86B3E]/30 rounded-xl text-[11px] text-[#B86B3E] leading-relaxed font-mono">
          {triageResult.disclaimer}
        </div>
      </div>
    </div>
  );
};
