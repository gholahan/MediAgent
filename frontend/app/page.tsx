'use client';

import { useEffect, useRef, useState } from 'react';
import {
  ReactFlow,
  Background,
  Controls,
  MiniMap,
  useNodesState,
  useEdgesState,
  MarkerType,
} from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import { useTriageStore } from '@/store/useTriageStore';
import { AgentNode } from '@/components/AgentNode';
import { Header } from '@/components/Header';
import { ConfigModal } from '@/components/ConfigModal';
import { Sidebar } from '@/components/Sidebar';
import { TaskProgressToast } from '@/components/TaskProgressToast';

const nodeTypes = { agentNode: AgentNode };

const INITIAL_NODES = [
  {
    id: 'supervisor',
    type: 'agentNode',
    position: { x: 350, y: 50 },
    data: { label: 'Chief Medical Supervisor', role: 'Supervisor', status: 'idle', visitCount: 0, activeTool: null, error: null },
  },
  {
    id: 'primary_analyst',
    type: 'agentNode',
    position: { x: 100, y: 240 },
    data: { label: 'Primary Triage Assessment & Guidelines', role: 'Primary Analyst', status: 'idle', visitCount: 0, activeTool: null, error: null },
  },
  {
    id: 'differential_analyst',
    type: 'agentNode',
    position: { x: 600, y: 240 },
    data: { label: 'Differential Diagnosis & Drug Safety', role: 'Differential Analyst', status: 'idle', visitCount: 0, activeTool: null, error: null },
  },
  {
    id: 'arbitrator',
    type: 'agentNode',
    position: { x: 350, y: 430 },
    data: { label: 'Clinical Arbitrator & Urgency Verdict', role: 'Arbitrator', status: 'idle', visitCount: 0, activeTool: null, error: null },
  },
];

const INITIAL_EDGES = [
  {
    id: 'sup-to-primary',
    source: 'supervisor',
    target: 'primary_analyst',
    animated: false,
    style: { stroke: '#4A709C', strokeWidth: 2 },
    markerEnd: { type: MarkerType.ArrowClosed, color: '#4A709C' },
  },
  {
    id: 'sup-to-diff',
    source: 'supervisor',
    target: 'differential_analyst',
    animated: false,
    style: { stroke: '#4A709C', strokeWidth: 2 },
    markerEnd: { type: MarkerType.ArrowClosed, color: '#4A709C' },
  },
  {
    id: 'primary-to-sup',
    source: 'primary_analyst',
    target: 'supervisor',
    animated: false,
    style: { stroke: '#4A709C', strokeWidth: 2 },
    markerEnd: { type: MarkerType.ArrowClosed, color: '#4A709C' },
  },
  {
    id: 'diff-to-sup',
    source: 'differential_analyst',
    target: 'supervisor',
    animated: false,
    style: { stroke: '#4A709C', strokeWidth: 2 },
    markerEnd: { type: MarkerType.ArrowClosed, color: '#4A709C' },
  },
  {
    id: 'sup-to-arb',
    source: 'supervisor',
    target: 'arbitrator',
    animated: false,
    style: { stroke: '#4A709C', strokeWidth: 2 },
    markerEnd: { type: MarkerType.ArrowClosed, color: '#4A709C' },
  },
];

export default function VisualizationDashboard() {
  const {
    patientAge,
    patientGender,
    presentingSymptoms,
    symptomDurationDays,
    currentMedications,
    medicalHistory,
    maxRounds,
    showConfigModal,
    runStatus,
    events,
    currentState,
    selectedEvent,
    activeTab,
    setPatientAge,
    setPatientGender,
    setPresentingSymptoms,
    setSymptomDurationDays,
    setCurrentMedications,
    setMedicalHistory,
    setMaxRounds,
    setShowConfigModal,
    setTaskId,
    setRunStatus,
    addEvent,
    setSelectedEvent,
    setActiveTab,
    resetRun,
  } = useTriageStore();

  const [nodes, setNodes, onNodesChange] = useNodesState(INITIAL_NODES);
  const [edges, _setEdges, onEdgesChange] = useEdgesState(INITIAL_EDGES);
  const [isSidebarCollapsed, setIsSidebarCollapsed] = useState(false);
  const [sidebarWidth, setSidebarWidth] = useState(420);
  const [triageResult, setTriageResult] = useState<any>(null);

  const eventSourceRef = useRef<EventSource | null>(null);
  const timelineEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    timelineEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [events]);

  const handleStartRun = async () => {
    setShowConfigModal(false);
    setIsSidebarCollapsed(true);
    try {
      if (eventSourceRef.current) {
        eventSourceRef.current.close();
      }

      resetRun();
      setRunStatus('starting');
      setNodes(INITIAL_NODES);
      setTriageResult(null);

      const symptomsList = presentingSymptoms.split(',').map((s) => s.trim()).filter(Boolean);
      const medsList = currentMedications ? currentMedications.split(',').map((m) => m.trim()).filter(Boolean) : [];
      const historyList = medicalHistory ? medicalHistory.split(',').map((h) => h.trim()).filter(Boolean) : [];

      addEvent({
        seq: 1,
        timestamp: new Date().toISOString(),
        event: 'system_status',
        node_name: 'supervisor',
        message: 'Initializing MediAgent background clinical triage session...',
      });

      setRunStatus('running');

      const res = await fetch('http://localhost:8000/api/v1/triage', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          patient_age: patientAge,
          patient_gender: patientGender,
          presenting_symptoms: symptomsList,
          symptom_duration_days: symptomDurationDays,
          current_medications: medsList,
          medical_history: historyList,
        }),
      });

      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || `Failed to start triage: ${res.statusText}`);
      }

      const data = await res.json();
      setTaskId(data.session_id);

      const es = new EventSource(`http://localhost:8000/api/v1/triage/stream/${data.session_id}`);
      eventSourceRef.current = es;

      es.onmessage = (event) => {
        try {
          const parsed = JSON.parse(event.data);
          handleStreamEvent(parsed);
        } catch (e) {
          console.error('Failed to parse SSE event:', e);
        }
      };

      ['node_start', 'node_end', 'tool_start', 'tool_end', 'run_complete', 'run_error', 'system_status', 'agent_turn', 'arbitrator_verdict'].forEach((eventType) => {
        es.addEventListener(eventType, (event: any) => {
          try {
            const parsed = JSON.parse(event.data);
            handleStreamEvent(parsed);
          } catch (e) {
            console.error(`Failed to parse SSE ${eventType} event:`, e);
          }
        });
      });

      es.onerror = (err) => {
        console.error('SSE connection error:', err);
        if (es.readyState === EventSource.CLOSED) {
          setRunStatus('success');
        }
      };

    } catch (err: any) {
      alert(err.message || 'Failed to start clinical triage');
      setRunStatus('error');
    }
  };

  const handleStreamEvent = (ev: any) => {
    if (ev.event_type === 'run_complete' && ev.data?.result) {
      setTriageResult(ev.data.result);
      setRunStatus('success');
    }

    addEvent({
      seq: ev.seq || events.length + 1,
      timestamp: ev.timestamp || new Date().toISOString(),
      event: ev.event_type,
      node_name: ev.node_name || 'supervisor',
      message: ev.event_type === 'run_complete' ? 'Clinical triage discussion completed successfully!' :
               ev.event_type === 'run_error' ? `Error: ${ev.data?.error}` :
               ev.content || ev.data?.message || JSON.stringify(ev.data),
    });
  };

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-[#111318] font-sans text-[#F1F3F5]">
      <div className="flex-1 flex flex-col relative overflow-hidden">
        <Header
          maxRounds={maxRounds}
          runStatus={runStatus}
          onOpenConfig={() => setShowConfigModal(true)}
          onStartRun={handleStartRun}
        />

        <div className="flex-1 relative">
          <ReactFlow
            nodes={nodes}
            edges={edges}
            nodeTypes={nodeTypes}
            onNodesChange={onNodesChange}
            onEdgesChange={onEdgesChange}
            fitView
            className="bg-[#111318]"
          >
            <Background color="#2C3340" gap={24} size={1} />
            <Controls className="bg-[#191D24]! border-[#2C3340]! rounded-xl! shadow-lg! [&>button]:bg-[#191D24]! [&>button]:border-[#2C3340]! [&>button]:text-[#4A709C]! hover:[&>button]:bg-[#202530]!" />
            <MiniMap className="bg-[#191D24]/90! border-[#2C3340]! rounded-xl! shadow-lg!" nodeColor="#468B63" maskColor="rgba(17, 19, 24, 0.75)" />
          </ReactFlow>

          {/* Refined Art-Directed Clinical Triage Report Modal */}
          {triageResult && (
            <div className="absolute inset-x-6 bottom-6 md:inset-x-auto md:right-8 md:bottom-8 z-40 bg-[#191D24]/95 border border-[#2C3340] rounded-2xl p-6 md:w-145 shadow-2xl backdrop-blur-xl animate-in fade-in slide-in-from-bottom-6 duration-300 max-h-[80vh] overflow-y-auto custom-scrollbar">
              <div className="flex items-center justify-between border-b border-[#2C3340] pb-4 mb-4">
                <div className="flex items-center space-x-3">
                  <div className="w-2.5 h-2.5 rounded-full bg-[#468B63]" />
                  <h2 className="text-xs font-bold uppercase tracking-wider text-[#F1F3F5] font-mono">Verified Clinical Triage Report</h2>
                </div>
                <button
                  onClick={() => setTriageResult(null)}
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
          )}
        </div>
      </div>

      <Sidebar
        activeTab={activeTab}
        events={events}
        currentState={currentState}
        selectedEvent={selectedEvent}
        setActiveTab={setActiveTab}
        setSelectedEvent={setSelectedEvent}
        timelineEndRef={timelineEndRef}
        isCollapsed={isSidebarCollapsed}
        setIsCollapsed={setIsSidebarCollapsed}
        sidebarWidth={sidebarWidth}
        setSidebarWidth={setSidebarWidth}
      />

      <ConfigModal
        isOpen={showConfigModal}
        patientAge={patientAge}
        patientGender={patientGender}
        presentingSymptoms={presentingSymptoms}
        symptomDurationDays={symptomDurationDays}
        currentMedications={currentMedications}
        medicalHistory={medicalHistory}
        maxRounds={maxRounds}
        setPatientAge={setPatientAge}
        setPatientGender={setPatientGender}
        setPresentingSymptoms={setPresentingSymptoms}
        setSymptomDurationDays={setSymptomDurationDays}
        setCurrentMedications={setCurrentMedications}
        setMedicalHistory={setMedicalHistory}
        setMaxRounds={setMaxRounds}
        onClose={() => setShowConfigModal(false)}
        onStartRun={handleStartRun}
      />

      <TaskProgressToast
        runStatus={runStatus}
        events={events}
      />
    </div>
  );
}
