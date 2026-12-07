'use client';

import React from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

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
    <div className="absolute inset-x-6 bottom-6 md:inset-x-auto md:right-8 md:bottom-8 z-40 bg-[#191D24]/95 border border-[#2C3340] rounded-2xl shadow-2xl backdrop-blur-xl animate-in fade-in slide-in-from-bottom-6 duration-300 max-h-[80vh] overflow-hidden flex flex-col md:w-145">
      <div className="sticky top-0 bg-[#191D24]/95 backdrop-blur-xl z-50 px-6 pt-6 pb-4 border-b border-[#2C3340]">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="w-2.5 h-2.5 rounded-full bg-[#468B63]" />
            <h2 className="text-xs font-bold uppercase tracking-wider text-[#F1F3F5] font-mono">
              Verified Clinical Triage Report
            </h2>
          </div>
          <button
            onClick={onClose}
            className="w-7 h-7 rounded-lg bg-[#202530] hover:bg-[#2C3340] text-[#949CA9] hover:text-[#F1F3F5] flex items-center justify-center transition-colors cursor-pointer text-xs font-mono"
          >
            ✕
          </button>
        </div>
      </div>

      <div className="overflow-y-auto custom-scrollbar px-6 py-4 space-y-5">
        {/* Urgency Badge Header */}
        <div className="flex items-center justify-between bg-[#111318] p-5 rounded-xl border border-[#2C3340]">
          <div>
            <span className="text-xs font-medium text-[#949CA9] uppercase tracking-wider block mb-2">
              Urgency Determination
            </span>
            <span
              className={`inline-flex items-center px-4 py-1.5 rounded-lg text-sm font-semibold uppercase tracking-wide border ${
                triageResult.urgency_level === 'emergency'
                  ? 'bg-[#A84848]/15 text-[#A84848] border-[#A84848]/30'
                  : triageResult.urgency_level === 'urgent'
                  ? 'bg-[#B86B3E]/15 text-[#B86B3E] border-[#B86B3E]/30'
                  : 'bg-[#468B63]/15 text-[#468B63] border-[#468B63]/30'
              }`}
            >
              {triageResult.urgency_level}
            </span>
          </div>
          {triageResult.discussion_rounds && (
            <div className="text-right">
              <span className="text-xs font-medium text-[#949CA9] uppercase tracking-wider block mb-2">
                Discussion Rounds
              </span>
              <span className="font-mono text-[#F1F3F5] font-semibold text-sm bg-[#202530] px-4 py-1.5 rounded-lg border border-[#2C3340]">
                {triageResult.discussion_rounds} Rounds
              </span>
            </div>
          )}
        </div>

        {/* Red Flags (if any) */}
        {triageResult.red_flags_detected && triageResult.red_flags_detected.length > 0 && (
          <div>
            <h3 className="text-sm font-semibold text-[#A84848] mb-2.5">⚠️ Red Flags Detected</h3>
            <div className="bg-[#A84848]/10 border border-[#A84848]/30 rounded-xl p-4">
              <ul className="space-y-2">
                {triageResult.red_flags_detected.map((flag: string, idx: number) => (
                  <li key={idx} className="text-sm text-[#A84848] flex items-start space-x-2">
                    <span className="font-bold">•</span>
                    <span>{flag}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        )}

        {/* Urgency Reasoning */}
        {triageResult.urgency_reasoning && (
          <div>
            <h3 className="text-sm font-semibold text-[#F1F3F5] mb-2.5">Clinical Reasoning</h3>
            <p className="text-sm text-[#E1E4E8] leading-relaxed bg-[#111318] p-4 rounded-xl border border-[#2C3340]">
              {triageResult.urgency_reasoning}
            </p>
          </div>
        )}

        {/* Consensus Summary (if available) */}
        {triageResult.consensus_summary && (
          <div>
            <h3 className="text-sm font-semibold text-[#F1F3F5] mb-2.5">Consensus Summary</h3>
            <p className="text-sm text-[#E1E4E8] leading-relaxed bg-[#111318] p-4 rounded-xl border border-[#2C3340]">
              {triageResult.consensus_summary}
            </p>
          </div>
        )}

        {/* Chat Response (Main Clinical Summary) */}
        {triageResult.chat_response && (
          <div>
            <h3 className="text-sm font-semibold text-[#F1F3F5] mb-2.5">Clinical Consultation Summary</h3>
            <div className="text-sm text-[#E1E4E8] leading-relaxed bg-[#111318] p-4 rounded-xl border border-[#2C3340] space-y-3 [&_p]:mb-3 [&_p]:leading-relaxed [&_strong]:text-[#F1F3F5] [&_strong]:font-semibold [&_ul]:list-disc [&_ul]:pl-5 [&_ul]:space-y-1.5 [&_ol]:list-decimal [&_ol]:pl-5 [&_ol]:space-y-1.5 [&_li]:leading-relaxed [&_h1]:text-base [&_h1]:font-semibold [&_h1]:mb-2 [&_h2]:text-sm [&_h2]:font-semibold [&_h2]:mb-2 [&_h3]:text-sm [&_h3]:font-medium [&_h3]:mb-1.5 [&_h4]:text-sm [&_h4]:font-medium [&_table]:w-full [&_table]:border-collapse [&_table]:my-3 [&_th]:border [&_th]:border-[#2C3340] [&_th]:bg-[#202530] [&_th]:px-3 [&_th]:py-2 [&_th]:text-left [&_th]:font-semibold [&_th]:text-sm [&_td]:border [&_td]:border-[#2C3340] [&_td]:px-3 [&_td]:py-2 [&_td]:text-sm [&_td]:leading-relaxed">
              <ReactMarkdown remarkPlugins={[remarkGfm]}>{triageResult.chat_response}</ReactMarkdown>
            </div>
          </div>
        )}

        {/* Recommended Actions */}
        {triageResult.recommended_actions && triageResult.recommended_actions.length > 0 && (
          <div>
            <h3 className="text-sm font-semibold text-[#F1F3F5] mb-2.5">Recommended Care Pathway</h3>
            <ul className="space-y-2.5 bg-[#111318] p-4 rounded-xl border border-[#2C3340]">
              {triageResult.recommended_actions.map((action: string, idx: number) => (
                <li key={idx} className="text-sm text-[#E1E4E8] flex items-start space-x-2.5 leading-relaxed">
                  <span className="text-[#468B63] font-bold text-base">•</span>
                  <span>{action}</span>
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* Questions for Doctor */}
        {triageResult.questions_for_doctor && triageResult.questions_for_doctor.length > 0 && (
          <div>
            <h3 className="text-sm font-semibold text-[#F1F3F5] mb-2.5">Questions for Your Healthcare Provider</h3>
            <ul className="space-y-2.5 bg-[#111318] p-4 rounded-xl border border-[#2C3340]">
              {triageResult.questions_for_doctor.map((question: string, idx: number) => (
                <li key={idx} className="text-sm text-[#E1E4E8] flex items-start space-x-2.5 leading-relaxed">
                  <span className="text-[#4A709C] font-bold text-base">?</span>
                  <span>{question}</span>
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* Drug Interactions */}
        {triageResult.drug_interactions && triageResult.drug_interactions.length > 0 && (
          <div>
            <h3 className="text-sm font-semibold text-[#F1F3F5] mb-2.5">Drug Interaction Check</h3>
            <div className="space-y-2 bg-[#111318] p-4 rounded-xl border border-[#2C3340]">
              {triageResult.drug_interactions.map((interaction: any, idx: number) => (
                <div key={idx} className="text-sm text-[#E1E4E8]">
                  <span className="font-semibold text-[#F1F3F5]">{interaction.drug || interaction.drugs}</span>
                  {interaction.status && (
                    <span className="ml-2 text-xs text-[#949CA9]">({interaction.status})</span>
                  )}
                  {interaction.description && (
                    <p className="text-xs text-[#949CA9] mt-1">{interaction.description}</p>
                  )}
                  {interaction.source && (
                    <p className="text-xs text-[#4A709C] mt-1">Source: {interaction.source}</p>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Mandatory Safety Disclaimer */}
        <div className="p-4 bg-[#B86B3E]/10 border border-[#B86B3E]/30 rounded-xl text-xs text-[#B86B3E] leading-relaxed">
          {triageResult.disclaimer}
        </div>
      </div>
    </div>
  );
};
