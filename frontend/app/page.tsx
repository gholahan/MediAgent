'use client';

import {
  ReactFlow,
  Background,
  Controls,
  MiniMap,
  useNodesState,
  useEdgesState,
} from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import { nodeTypes, INITIAL_NODES, INITIAL_EDGES } from '@/constants/triageFlow';
import { useTriageExecution } from '@/hooks/useTriageExecution';
import { Header } from '@/components/Header';
import { Sidebar } from '@/components/Sidebar';
import { ConfigModal } from '@/components/ConfigModal';
import { TaskProgressToast } from '@/components/TaskProgressToast';
import { TriageReportModal } from '@/components/TriageReportModal';
import { UserSettingsMenu } from '@/components/UserSettingsMenu';

export default function VisualizationDashboard() {
  const [nodes, setNodes, onNodesChange] = useNodesState(INITIAL_NODES);
  const [edges, setEdges, onEdgesChange] = useEdgesState(INITIAL_EDGES);

  const {
    triageResult,
    setTriageResult,
    isSidebarCollapsed,
    setIsSidebarCollapsed,
    sidebarWidth,
    setSidebarWidth,
    timelineEndRef,
    handleStartRun,
    store,
  } = useTriageExecution(setNodes, setEdges);

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-[#111318] font-sans text-[#F1F3F5]">
      <div className="flex-1 flex flex-col relative overflow-hidden">
        <Header
          maxRounds={store.maxRounds}
          runStatus={store.runStatus}
          onOpenConfig={() => store.setShowConfigModal(true)}
          onStartRun={handleStartRun}
        />

        <div className="flex-1 relative">
          <div className="absolute top-4 right-4 z-20">
            <UserSettingsMenu />
          </div>
          <ReactFlow
            nodes={nodes}
            edges={edges}
            nodeTypes={nodeTypes}
            onNodesChange={onNodesChange}
            onEdgesChange={onEdgesChange}
            fitView
            fitViewOptions={{ padding: 0.3, maxZoom: 0.8 }}
            className="bg-[#111318]"
          >
            <Background color="#2C3340" gap={24} size={1} />
            <Controls className="bg-[#191D24]! border-[#2C3340]! rounded-xl! shadow-lg! [&>button]:bg-[#191D24]! [&>button]:border-[#2C3340]! [&>button]:text-[#4A709C]! hover:[&>button]:bg-[#202530]!" />
            <MiniMap className="bg-[#191D24]/90! border-[#2C3340]! rounded-xl! shadow-lg!" nodeColor="#468B63" maskColor="rgba(17, 19, 24, 0.75)" />
          </ReactFlow>

          <TriageReportModal
            triageResult={triageResult}
            onClose={() => setTriageResult(null)}
          />

          {/* View Report Button - Shows when triage is complete but modal is closed */}
          {store.runStatus === 'success' && !triageResult && store.taskId && (
            <button
              onClick={() => setTriageResult({})}
              className="absolute bottom-6 right-8 z-30 px-6 py-3 bg-[#468B63] hover:bg-[#3A7352] text-white font-semibold rounded-xl shadow-2xl transition-all duration-300 hover:scale-105 flex items-center space-x-3 animate-in fade-in slide-in-from-bottom-4 cursor-pointer"
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
              </svg>
              <span>View Triage Report</span>
            </button>
          )}
        </div>
      </div>

      <Sidebar
        activeTab={store.activeTab}
        events={store.events}
        currentState={store.currentState}
        selectedEvent={store.selectedEvent}
        setActiveTab={store.setActiveTab}
        setSelectedEvent={store.setSelectedEvent}
        timelineEndRef={timelineEndRef}
        isCollapsed={isSidebarCollapsed}
        setIsCollapsed={setIsSidebarCollapsed}
        sidebarWidth={sidebarWidth}
        setSidebarWidth={setSidebarWidth}
      />

      <ConfigModal
        isOpen={store.showConfigModal}
        patientAge={store.patientAge}
        patientGender={store.patientGender}
        presentingSymptoms={store.presentingSymptoms}
        symptomDurationDays={store.symptomDurationDays}
        currentMedications={store.currentMedications}
        medicalHistory={store.medicalHistory}
        maxRounds={store.maxRounds}
        setPatientAge={store.setPatientAge}
        setPatientGender={store.setPatientGender}
        setPresentingSymptoms={store.setPresentingSymptoms}
        setSymptomDurationDays={store.setSymptomDurationDays}
        setCurrentMedications={store.setCurrentMedications}
        setMedicalHistory={store.setMedicalHistory}
        setMaxRounds={store.setMaxRounds}
        onClose={() => store.setShowConfigModal(false)}
        onStartRun={handleStartRun}
      />

      <TaskProgressToast
        runStatus={store.runStatus}
        events={store.events}
      />
    </div>
  );
}
