"use client";

import { useCallback, useState } from 'react';
import {
    ReactFlow,
    useNodesState,
    useEdgesState,
    addEdge,
    Background,
    Controls,
    Connection,
    MarkerType,
} from '@xyflow/react';
import '@xyflow/react/dist/style.css';

import CustomNode from '@/components/Graph/CustomNode';

const nodeTypes = {
    custom: CustomNode,
};

const initialNodes = [
    { id: '1', type: 'custom', position: { x: 350, y: 50 }, data: { label: 'API Gateway', icon: '🌐' } },
    { id: '2', type: 'custom', position: { x: 350, y: 150 }, data: { label: 'Intent Classifier', icon: '🎯' }, className: 'active' },
    { id: '3', type: 'custom', position: { x: 350, y: 250 }, data: { label: 'Router', icon: '🔀' } },
    { id: '4', type: 'custom', position: { x: 50, y: 350 }, data: { label: 'FAQ', icon: '❓' } },
    { id: '5', type: 'custom', position: { x: 350, y: 350 }, data: { label: 'Tech Support', icon: '🔧' } },
    { id: '6', type: 'custom', position: { x: 650, y: 350 }, data: { label: 'Billing', icon: '💳' } },
    { id: '7', type: 'custom', position: { x: 350, y: 480 }, data: { label: 'Guardrails', icon: '🛡️' }, style: { borderStyle: 'dashed' } },
];

const initialEdges = [
    { id: 'e1-2', source: '1', target: '2', type: 'smoothstep', markerEnd: { type: MarkerType.ArrowClosed } },
    { id: 'e2-3', source: '2', target: '3', type: 'smoothstep', markerEnd: { type: MarkerType.ArrowClosed } },
    { id: 'e3-4', source: '3', target: '4', type: 'smoothstep', markerEnd: { type: MarkerType.ArrowClosed } },
    { id: 'e3-5', source: '3', target: '5', type: 'smoothstep', markerEnd: { type: MarkerType.ArrowClosed } },
    { id: 'e3-6', source: '3', target: '6', type: 'smoothstep', markerEnd: { type: MarkerType.ArrowClosed } },
    { id: 'e4-7', source: '4', target: '7', type: 'smoothstep', markerEnd: { type: MarkerType.ArrowClosed } },
    { id: 'e5-7', source: '5', target: '7', type: 'smoothstep', markerEnd: { type: MarkerType.ArrowClosed } },
    { id: 'e6-7', source: '6', target: '7', type: 'smoothstep', markerEnd: { type: MarkerType.ArrowClosed } },
];

export default function GraphPage() {
    const [nodes, setNodes, onNodesChange] = useNodesState(initialNodes);
    const [edges, setEdges, onEdgesChange] = useEdgesState(initialEdges);
    const [traceStep, setTraceStep] = useState(-1);

    const onConnect = useCallback(
        (params: Connection) => setEdges((eds) => addEdge({ ...params, type: 'smoothstep', markerEnd: { type: MarkerType.ArrowClosed } }, eds)),
        [setEdges],
    );

    const runTrace = () => {
        // Reset
        setNodes((nds) => nds.map((n) => ({ ...n, data: { ...n.data, isActive: false }, className: '' })));
        setTraceStep(-1);

        const sequence = [
            { step: 0, nodeId: '1', delay: 0 },
            { step: 1, nodeId: '2', delay: 800 },
            { step: 2, nodeId: '3', delay: 1600 },
            { step: 3, nodeId: '5', delay: 2400 }, // Tech Support
        ];

        sequence.forEach(({ step, nodeId, delay }) => {
            setTimeout(() => {
                setTraceStep(step);
                setNodes((nds) =>
                    nds.map((n) => ({
                        ...n,
                        data: {
                            ...n.data,
                            isActive: n.id === nodeId || (n.data.isActive)
                        },
                        // We also need to update the className on the node object itself because ReactFlow uses that too?
                        // Actually our CustomNode relies on data.isActive, but let's be safe and toggle className too if needed.
                        className: (n.id === nodeId || n.data.isActive) ? 'active' : ''
                    }))
                );
            }, delay);
        });
    };

    return (
        <>
            <div className="page-header">
                <div className="header-content">
                    <div className="breadcrumb">
                        <span>Projects</span>
                        <span className="separator">/</span>
                        <span className="current">Customer Service AI Validation</span>
                    </div>
                    <h1 className="page-title">Agent Graph Visualiser</h1>
                </div>
                <div className="header-actions">
                    <button className="quick-action-btn primary" onClick={runTrace}>
                        <span className="action-icon">▶️</span>
                        <span>Run Trace</span>
                    </button>
                    <button className="quick-action-btn">
                        <span className="action-icon">⚙️</span>
                        <span>Config</span>
                    </button>
                </div>
            </div>

            <div className="workspace-layout">
                <div className="graph-area" style={{ display: 'block' }}>
                    <ReactFlow
                        nodes={nodes}
                        edges={edges}
                        onNodesChange={onNodesChange}
                        onEdgesChange={onEdgesChange}
                        onConnect={onConnect}
                        nodeTypes={nodeTypes}
                        fitView
                        attributionPosition="bottom-left"
                    >
                        <Background color="#cbd5e1" gap={20} size={1} />
                        <Controls />
                    </ReactFlow>
                </div>

                <div className="trace-sidebar">
                    <div className="sidebar-header">
                        <h3 style={{ fontSize: '16px', fontWeight: 600, color: '#1e293b', margin: 0 }}>Live Trace</h3>
                        <div style={{ fontSize: '12px', color: '#64748b', marginTop: '4px' }}>Trace ID: #99281-AD</div>
                    </div>
                    <div className="trace-list">
                        <div className={`timeline-item ${traceStep >= 0 ? 'success' : ''}`}>
                            <div className="timeline-time">10:42:01.050</div>
                            <div className="timeline-title">Input Received</div>
                            <div className="timeline-desc">Prompt: "Reset password"</div>
                        </div>
                        <div className={`timeline-item ${traceStep >= 1 ? 'success' : ''}`}>
                            <div className="timeline-time">10:42:01.120</div>
                            <div className="timeline-title">Intent Classified <span className="badge badge-success">0.98 Conf</span></div>
                            <div className="timeline-desc">Type: Technical Support</div>
                        </div>
                        <div className={`timeline-item ${traceStep >= 2 ? 'success' : ''}`}>
                            <div className="timeline-time">10:42:01.150</div>
                            <div className="timeline-title">Routing</div>
                            <div className="timeline-desc">Routed to: Tech Support Agent</div>
                        </div>
                        <div className={`timeline-item ${traceStep >= 3 ? 'success' : ''}`} style={{ transition: 'all 0.3s' }}>
                            <div className="timeline-time">10:42:02.300</div>
                            <div className="timeline-title">Agent Processing...</div>
                            <div className="timeline-desc" style={{ borderLeft: '2px solid #059669' }}>Retrieving kb_02 docs...</div>
                        </div>
                    </div>
                </div>
            </div>
        </>
    );
}
