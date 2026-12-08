import { useState, useRef, useEffect } from 'react';
import { useTriageStore } from '@/store/useTriageStore';
import { INITIAL_NODES, INITIAL_EDGES } from '@/constants/triageFlow';
import { apiClient } from '@/lib/axios';
import { useUserStore } from '@/features/auth/user.store';

export function useTriageExecution(setNodes: (nodes: any) => void, setEdges: (edges: any) => void) {
  const store = useTriageStore();
  const {
    patientAge,
    patientGender,
    presentingSymptoms,
    symptomDurationDays,
    currentMedications,
    medicalHistory,
    setShowConfigModal,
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
    setTaskId,
    setRunStatus,
    addEvent,
    setSelectedEvent,
    setActiveTab,
    resetRun,
    maxRounds,
  } = store;

  const [triageResult, setTriageResult] = useState<any>(null);
  const [isSidebarCollapsed, setIsSidebarCollapsed] = useState(false);
  const [sidebarWidth, setSidebarWidth] = useState(370);

  const eventSourceRef = useRef<EventSource | null>(null);
  const timelineEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    timelineEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [events]);

  const handleStreamEvent = (ev: any) => {
    if (ev.event_type === 'run_complete' || ev.event_type === 'run_error') {
      if (eventSourceRef.current) {
        eventSourceRef.current.close();
        eventSourceRef.current = null;
      }
    }

    if (ev.event_type === 'run_complete' && ev.data?.result) {
      setTriageResult(ev.data.result);
      setRunStatus('success');
      setNodes((nds: any[]) =>
        nds.map((node) => ({
          ...node,
          data: { ...node.data, status: 'idle', activeTool: null },
        }))
      );
      setEdges((eds: any[]) =>
        eds.map((edge: any) => ({
          ...edge,
          animated: false,
          style: { ...edge.style, stroke: '#4A709C', strokeWidth: 2 },
        }))
      );
    }

    const targetNodeId = ev.node_name || ev.originating_node;
    if (targetNodeId) {
      setNodes((nds: any[]) =>
        nds.map((node) => {
          if (node.id === targetNodeId) {
            const currentVisits = node.data.visitCount || 0;
            let newStatus = node.data.status;
            let activeTool = node.data.activeTool;
            let visitCount = currentVisits;

            if (ev.event_type === 'node_start' || ev.event_type === 'agent_turn') {
              newStatus = 'active';
              visitCount = currentVisits + 1;
            } else if (ev.event_type === 'node_end') {
              newStatus = 'idle';
              activeTool = null;
            } else if (ev.event_type === 'tool_start') {
              newStatus = 'active';
              activeTool = ev.tool_name || null;
            } else if (ev.event_type === 'tool_end') {
              activeTool = null;
            } else if (ev.event_type === 'run_error') {
              newStatus = 'idle';
            }

            return {
              ...node,
              data: {
                ...node.data,
                status: newStatus,
                visitCount,
                activeTool,
                error: ev.event_type === 'run_error' ? ev.data?.error : node.data.error,
              },
            };
          }
          return node;
        })
      );

      // Animate strictly the relevant one-way directional edge at a time
      setEdges((eds: any[]) =>
        eds.map((edge: any) => {
          let isActive = false;
          if (ev.event_type !== 'node_end') {
            // Going TO the agent from supervisor
            if (targetNodeId === 'primary_analyst') {
              isActive = edge.id === 'sup-to-primary';
            } else if (targetNodeId === 'differential_analyst') {
              isActive = edge.id === 'sup-to-diff';
            } else if (targetNodeId === 'arbitrator') {
              isActive = edge.id === 'sup-to-arb';
            }
          } else {
            // Returning FROM the agent back to supervisor
            if (targetNodeId === 'primary_analyst') {
              isActive = edge.id === 'primary-to-sup';
            } else if (targetNodeId === 'differential_analyst') {
              isActive = edge.id === 'diff-to-sup';
            }
          }
          return {
            ...edge,
            animated: isActive,
            style: {
              ...edge.style,
              stroke: isActive ? '#468B63' : '#4A709C',
              strokeWidth: isActive ? 3 : 2,
            },
          };
        })
      );
    }

    let msg = '';
    if (ev.event_type === 'run_complete') {
      msg = 'Clinical triage discussion completed successfully!';
    } else if (ev.event_type === 'run_error') {
      msg = `Error: ${ev.data?.error}`;
    } else if (ev.content) {
      msg = ev.content;
    } else if (ev.data?.message) {
      msg = ev.data.message;
    } else if (ev.tool_name) {
      msg = `Tool: ${ev.tool_name}`;
    } else {
      const jsonStr = JSON.stringify(ev.data || {});
      msg = jsonStr !== '{}' ? jsonStr : '';
    }

    addEvent({
      seq: ev.seq || events.length + 1,
      timestamp: ev.timestamp || new Date().toISOString(),
      event: ev.event_type,
      node_name: ev.node_name || 'supervisor',
      message: msg,
    });
  };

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
      setEdges(INITIAL_EDGES);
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

      const response = await apiClient.post('/triage', {
        patient_age: patientAge,
        patient_gender: patientGender,
        presenting_symptoms: symptomsList,
        symptom_duration_days: symptomDurationDays,
        current_medications: medsList,
        medical_history: historyList,
      });

      const data = response.data;
      setTaskId(data.session_id);

      const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
      const es = new EventSource(`${apiUrl}/triage/stream/${data.session_id}`, {
        withCredentials: true,
      });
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
        if (es.readyState === EventSource.CLOSED || !eventSourceRef.current) {
          es.close();
        }
      };

    } catch (err: any) {
      alert(err.message || 'Failed to start clinical triage');
      setRunStatus('error');
    }
  };

  return {
    triageResult,
    setTriageResult,
    isSidebarCollapsed,
    setIsSidebarCollapsed,
    sidebarWidth,
    setSidebarWidth,
    timelineEndRef,
    handleStartRun,
    store,
  };
}
