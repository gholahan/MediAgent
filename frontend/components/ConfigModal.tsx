'use client';

import React from 'react';

interface ConfigModalProps {
  isOpen: boolean;
  patientAge: number;
  patientGender: string;
  presentingSymptoms: string;
  symptomDurationDays: number;
  currentMedications: string;
  medicalHistory: string;
  maxRounds: number;
  setPatientAge: (val: number) => void;
  setPatientGender: (val: string) => void;
  setPresentingSymptoms: (val: string) => void;
  setSymptomDurationDays: (val: number) => void;
  setCurrentMedications: (val: string) => void;
  setMedicalHistory: (val: string) => void;
  setMaxRounds: (val: number) => void;
  onClose: () => void;
  onStartRun: () => void;
}

export const ConfigModal: React.FC<ConfigModalProps> = ({
  isOpen,
  patientAge,
  patientGender,
  presentingSymptoms,
  symptomDurationDays,
  currentMedications,
  medicalHistory,
  maxRounds,
  setPatientAge,
  setPatientGender,
  setPresentingSymptoms,
  setSymptomDurationDays,
  setCurrentMedications,
  setMedicalHistory,
  setMaxRounds,
  onClose,
  onStartRun,
}) => {
  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-[#111318]/80 backdrop-blur-md animate-in fade-in duration-200">
      <div className="bg-[#191D24] border border-[#2C3340] rounded-2xl p-6 w-[580px] shadow-2xl space-y-5">
        <div className="flex items-center justify-between border-b border-[#2C3340] pb-3.5">
          <div className="flex items-center space-x-2.5">
            <div className="w-2.5 h-2.5 rounded-full bg-[#468B63]" />
            <h2 className="text-xs font-bold text-[#F1F3F5] tracking-wider uppercase font-mono">Patient Clinical Triage Intake</h2>
          </div>
          <button onClick={onClose} className="text-[#949CA9] hover:text-[#F1F3F5] text-xs font-mono w-7 h-7 rounded-lg bg-[#202530] flex items-center justify-center border border-[#2C3340] hover:bg-[#2C3340] transition-colors cursor-pointer">
            ✕
          </button>
        </div>

        <div className="space-y-4 text-xs">
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-[#949CA9] font-bold mb-1.5 uppercase tracking-wider text-[11px]">Patient Age (Years)</label>
              <input
                type="number"
                value={patientAge}
                onChange={(e) => setPatientAge(Number(e.target.value))}
                className="w-full bg-[#111318] border border-[#2C3340] rounded-xl px-3.5 py-2.5 text-[#F1F3F5] font-mono focus:outline-none focus:border-[#4A709C] transition-all shadow-inner"
              />
            </div>

            <div>
              <label className="block text-[#949CA9] font-bold mb-1.5 uppercase tracking-wider text-[11px]">Gender</label>
              <select
                value={patientGender}
                onChange={(e) => setPatientGender(e.target.value)}
                className="w-full bg-[#111318] border border-[#2C3340] rounded-xl px-3.5 py-2.5 text-[#F1F3F5] focus:outline-none focus:border-[#4A709C] transition-all shadow-inner cursor-pointer"
              >
                <option value="male">Male</option>
                <option value="female">Female</option>
                <option value="other">Other</option>
              </select>
            </div>
          </div>

          <div>
            <label className="block text-[#949CA9] font-bold mb-1.5 uppercase tracking-wider text-[11px]">Presenting Symptoms (Comma separated)</label>
            <input
              type="text"
              value={presentingSymptoms}
              onChange={(e) => setPresentingSymptoms(e.target.value)}
              className="w-full bg-[#111318] border border-[#2C3340] rounded-xl px-3.5 py-2.5 text-[#F1F3F5] focus:outline-none focus:border-[#4A709C] transition-all shadow-inner"
              placeholder="e.g. persistent dry cough, chest tightness, low fever"
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-[#949CA9] font-bold mb-1.5 uppercase tracking-wider text-[11px]">Symptom Duration (Days)</label>
              <input
                type="number"
                value={symptomDurationDays}
                onChange={(e) => setSymptomDurationDays(Number(e.target.value))}
                className="w-full bg-[#111318] border border-[#2C3340] rounded-xl px-3.5 py-2.5 text-[#F1F3F5] font-mono focus:outline-none focus:border-[#4A709C] transition-all shadow-inner"
              />
            </div>

            <div>
              <label className="block text-[#949CA9] font-bold mb-1.5 uppercase tracking-wider text-[11px]">Max Discussion Rounds</label>
              <input
                type="number"
                value={maxRounds}
                onChange={(e) => setMaxRounds(Number(e.target.value))}
                min={1}
                max={5}
                className="w-full bg-[#111318] border border-[#2C3340] rounded-xl px-3.5 py-2.5 text-[#F1F3F5] font-mono focus:outline-none focus:border-[#4A709C] transition-all shadow-inner"
              />
            </div>
          </div>

          <div>
            <label className="block text-[#949CA9] font-bold mb-1.5 uppercase tracking-wider text-[11px]">Current Medications (Comma separated)</label>
            <input
              type="text"
              value={currentMedications}
              onChange={(e) => setCurrentMedications(e.target.value)}
              className="w-full bg-[#111318] border border-[#2C3340] rounded-xl px-3.5 py-2.5 text-[#F1F3F5] focus:outline-none focus:border-[#4A709C] transition-all shadow-inner"
              placeholder="e.g. aspirin, ibuprofen"
            />
          </div>

          <div>
            <label className="block text-[#949CA9] font-bold mb-1.5 uppercase tracking-wider text-[11px]">Medical History / Conditions</label>
            <input
              type="text"
              value={medicalHistory}
              onChange={(e) => setMedicalHistory(e.target.value)}
              className="w-full bg-[#111318] border border-[#2C3340] rounded-xl px-3.5 py-2.5 text-[#F1F3F5] focus:outline-none focus:border-[#4A709C] transition-all shadow-inner"
              placeholder="e.g. mild hypertension, former smoker"
            />
          </div>
        </div>

        <div className="flex items-center justify-end space-x-3 pt-3 border-t border-[#2C3340]">
          <button
            onClick={onClose}
            className="px-4 py-2 bg-[#202530] hover:bg-[#2C3340] text-[#949CA9] hover:text-[#F1F3F5] rounded-xl text-xs font-semibold transition-all border border-[#2C3340] cursor-pointer"
          >
            Cancel
          </button>
          <button
            onClick={() => {
              onStartRun();
              onClose();
            }}
            className="px-5 py-2 bg-[#468B63] hover:bg-[#3B7A57] text-[#F1F3F5] rounded-xl text-xs font-bold transition-all shadow-md cursor-pointer border border-[#468B63]/40"
          >
            Start Clinical Triage
          </button>
        </div>
      </div>
    </div>
  );
};
