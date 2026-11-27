'use client';

import { create } from 'zustand';

interface TriageState {
  patientAge: number;
  patientGender: string;
  presentingSymptoms: string;
  symptomDurationDays: number;
  currentMedications: string;
  medicalHistory: string;
  maxRounds: number;
  showConfigModal: boolean;
  taskId: string | null;
  runStatus: string;
  events: any[];
  currentState: any;
  selectedEvent: any;
  activeTab: 'timeline' | 'inspector';

  setPatientAge: (age: number) => void;
  setPatientGender: (gender: string) => void;
  setPresentingSymptoms: (symptoms: string) => void;
  setSymptomDurationDays: (days: number) => void;
  setCurrentMedications: (meds: string) => void;
  setMedicalHistory: (history: string) => void;
  setMaxRounds: (rounds: number) => void;
  setShowConfigModal: (show: boolean) => void;
  setTaskId: (taskId: string | null) => void;
  setRunStatus: (status: string) => void;
  setEvents: (events: any[] | ((prev: any[]) => any[])) => void;
  addEvent: (event: any) => void;
  setCurrentState: (state: any) => void;
  setSelectedEvent: (event: any) => void;
  setActiveTab: (tab: 'timeline' | 'inspector') => void;
  resetRun: () => void;
}

export const useTriageStore = create<TriageState>((set) => ({
  patientAge: 35,
  patientGender: 'male',
  presentingSymptoms: 'persistent dry cough, chest tightness',
  symptomDurationDays: 5,
  currentMedications: 'aspirin',
  medicalHistory: 'mild hypertension',
  maxRounds: 2,
  showConfigModal: false,
  taskId: null,
  runStatus: 'idle',
  events: [],
  currentState: {},
  selectedEvent: null,
  activeTab: 'timeline',

  setPatientAge: (patientAge) => set({ patientAge }),
  setPatientGender: (patientGender) => set({ patientGender }),
  setPresentingSymptoms: (presentingSymptoms) => set({ presentingSymptoms }),
  setSymptomDurationDays: (symptomDurationDays) => set({ symptomDurationDays }),
  setCurrentMedications: (currentMedications) => set({ currentMedications }),
  setMedicalHistory: (medicalHistory) => set({ medicalHistory }),
  setMaxRounds: (maxRounds) => set({ maxRounds }),
  setShowConfigModal: (showConfigModal) => set({ showConfigModal }),
  setTaskId: (taskId) => set({ taskId }),
  setRunStatus: (runStatus) => set({ runStatus }),
  setEvents: (events) => set((state) => ({ events: typeof events === 'function' ? events(state.events) : events })),
  addEvent: (event) => set((state) => ({ events: [...state.events, event] })),
  setCurrentState: (currentState) => set({ currentState }),
  setSelectedEvent: (selectedEvent) => set({ selectedEvent }),
  setActiveTab: (activeTab) => set({ activeTab }),
  resetRun: () => set({ events: [], currentState: {}, taskId: null, runStatus: 'idle', selectedEvent: null }),
}));

export const useDebateStore = useTriageStore;
