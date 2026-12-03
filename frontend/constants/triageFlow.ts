import { MarkerType } from '@xyflow/react';
import { AgentNode } from '@/components/AgentNode';

export const nodeTypes = { agentNode: AgentNode };

export const INITIAL_NODES = [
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

export const INITIAL_EDGES = [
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
