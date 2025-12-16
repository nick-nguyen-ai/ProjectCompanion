"use client";

import { useState } from 'react';
import { useProjectData } from '@/hooks/useProjectData';

export default function Workflows() {
    const { project } = useProjectData();
    const [runningWorkflows, setRunningWorkflows] = useState<Set<string>>(new Set());
    const projectName = project?.project_metadata?.name || "ChatEval Validation Project";

    const handleNewWorkflow = () => {
        alert('New Workflow: This would open a workflow creation dialog. In a full implementation, you can define steps, triggers, and conditions.');
    };

    const handleRunWorkflow = (workflowId: string, workflowName: string) => {
        if (runningWorkflows.has(workflowId)) return;
        
        setRunningWorkflows(prev => new Set(prev).add(workflowId));
        
        // Simulate workflow execution
        setTimeout(() => {
            setRunningWorkflows(prev => {
                const next = new Set(prev);
                next.delete(workflowId);
                return next;
            });
            alert(`${workflowName} completed successfully!`);
        }, 3000);
    };

    return (
        <>
            <div className="page-header">
                <div className="header-content">
                    <div className="breadcrumb">
                        <span>Projects</span>
                        <span className="separator">/</span>
                        <span className="current">{projectName}</span>
                    </div>
                    <h1 className="page-title">Workflow Runner</h1>
                    <p className="page-subtitle">Orchestrate and execute automated validation pipelines</p>
                </div>
                <div className="header-actions">
                    <button 
                        className="quick-action-btn primary"
                        onClick={handleNewWorkflow}
                    >
                        <span className="action-icon">+</span>
                        <span>New Workflow</span>
                    </button>
                </div>
            </div>

            <div className="active-runs" style={{ marginBottom: '30px' }}>
                <h3 style={{ fontSize: '14px', textTransform: 'uppercase', color: '#94a3b8', marginBottom: '12px', fontWeight: 700 }}>Running Now</h3>
                <div className="run-progress-card" style={{ background: 'white', border: '1px solid #e2e8f0', borderLeft: '4px solid #059669', borderRadius: '8px', padding: '16px 20px', display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px' }}>
                    <div className="run-info">
                        <h4 style={{ margin: '0 0 4px 0', color: '#1e293b', fontSize: '15px' }}>Full Regression Suite</h4>
                        <p style={{ margin: 0, color: '#64748b', fontSize: '13px' }}>Running step 3/8: Specialized Agent Benchmarks</p>
                    </div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
                        <span style={{ fontSize: '14px', fontWeight: 600, color: '#059669' }}>35%</span>
                        <div className="progress-circle" style={{ width: '40px', height: '40px', borderRadius: '50%', border: '3px solid #e2e8f0', borderTopColor: '#059669', animation: 'spin 1s linear infinite' }}></div>
                    </div>
                </div>
            </div>

            <h3 style={{ fontSize: '14px', textTransform: 'uppercase', color: '#94a3b8', marginBottom: '12px', fontWeight: 700 }}>Available Workflows</h3>
            <div className="workflow-grid" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(340px, 1fr))', gap: '24px' }}>
                {/* Workflow 1 */}
                <div className="workflow-card" style={{ background: 'white', border: '1px solid #e2e8f0', borderRadius: '12px', padding: '24px', transition: 'all 0.2s' }}>
                    <div className="wf-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '16px' }}>
                        <div className="wf-icon" style={{ width: '44px', height: '44px', background: '#f1f5f9', color: '#475569', borderRadius: '10px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '22px' }}>🧪</div>
                        <span className="wf-status ready" style={{ background: '#dcfce7', color: '#166534', fontSize: '11px', fontWeight: 600, padding: '4px 8px', borderRadius: '20px', textTransform: 'uppercase' }}>Ready</span>
                    </div>
                    <div className="wf-title" style={{ fontSize: '17px', fontWeight: 600, color: '#1e293b', marginBottom: '6px' }}>Smoke Test</div>
                    <div className="wf-desc" style={{ color: '#64748b', fontSize: '14px', lineHeight: 1.5, marginBottom: '20px', height: '42px', overflow: 'hidden' }}>Quick verification of API endpoints and basic agent responses.</div>
                    <div className="wf-meta" style={{ display: 'flex', gap: '16px', marginBottom: '20px', fontSize: '13px', color: '#94a3b8' }}>
                        <div className="wf-meta-item" style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>⏱️ 2m</div>
                        <div className="wf-meta-item" style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>⚡ Low Cost</div>
                    </div>
                    <button 
                        className="run-btn" 
                        onClick={() => handleRunWorkflow('smoke-test', 'Smoke Test')}
                        disabled={runningWorkflows.has('smoke-test')}
                        style={{ 
                            width: '100%', 
                            background: runningWorkflows.has('smoke-test') ? '#f1f5f9' : 'white', 
                            border: '1px solid #cbd5e1', 
                            color: runningWorkflows.has('smoke-test') ? '#94a3b8' : '#334155', 
                            padding: '10px', 
                            borderRadius: '8px', 
                            fontWeight: 600, 
                            cursor: runningWorkflows.has('smoke-test') ? 'not-allowed' : 'pointer', 
                            display: 'flex', 
                            alignItems: 'center', 
                            justifyContent: 'center', 
                            gap: '8px' 
                        }}
                    >
                        {runningWorkflows.has('smoke-test') ? '⏳ Running...' : '▶ Run Smoke Test'}
                    </button>
                </div>

                {/* Workflow 2 */}
                <div className="workflow-card" style={{ background: 'white', border: '1px solid #e2e8f0', borderRadius: '12px', padding: '24px', transition: 'all 0.2s' }}>
                    <div className="wf-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '16px' }}>
                        <div className="wf-icon" style={{ width: '44px', height: '44px', background: '#f1f5f9', color: '#475569', borderRadius: '10px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '22px' }}>🛡️</div>
                        <span className="wf-status ready" style={{ background: '#dcfce7', color: '#166534', fontSize: '11px', fontWeight: 600, padding: '4px 8px', borderRadius: '20px', textTransform: 'uppercase' }}>Ready</span>
                    </div>
                    <div className="wf-title" style={{ fontSize: '17px', fontWeight: 600, color: '#1e293b', marginBottom: '6px' }}>Guardrail Validation</div>
                    <div className="wf-desc" style={{ color: '#64748b', fontSize: '14px', lineHeight: 1.5, marginBottom: '20px', height: '42px', overflow: 'hidden' }}>Deep scan for PII leakage, toxicity, and refusal compliance.</div>
                    <div className="wf-meta" style={{ display: 'flex', gap: '16px', marginBottom: '20px', fontSize: '13px', color: '#94a3b8' }}>
                        <div className="wf-meta-item" style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>⏱️ 15m</div>
                        <div className="wf-meta-item" style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>⚡ Med Cost</div>
                    </div>
                    <button 
                        className="run-btn" 
                        onClick={() => handleRunWorkflow('guardrail', 'Guardrail Validation')}
                        disabled={runningWorkflows.has('guardrail')}
                        style={{ 
                            width: '100%', 
                            background: runningWorkflows.has('guardrail') ? '#f1f5f9' : 'white', 
                            border: '1px solid #cbd5e1', 
                            color: runningWorkflows.has('guardrail') ? '#94a3b8' : '#334155', 
                            padding: '10px', 
                            borderRadius: '8px', 
                            fontWeight: 600, 
                            cursor: runningWorkflows.has('guardrail') ? 'not-allowed' : 'pointer', 
                            display: 'flex', 
                            alignItems: 'center', 
                            justifyContent: 'center', 
                            gap: '8px' 
                        }}
                    >
                        {runningWorkflows.has('guardrail') ? '⏳ Running...' : '▶ Run Validation'}
                    </button>
                </div>

                {/* Workflow 3 */}
                <div className="workflow-card" style={{ background: 'white', border: '1px solid #e2e8f0', borderRadius: '12px', padding: '24px', transition: 'all 0.2s' }}>
                    <div className="wf-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '16px' }}>
                        <div className="wf-icon" style={{ width: '44px', height: '44px', background: '#f1f5f9', color: '#475569', borderRadius: '10px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '22px' }}>📈</div>
                        <span className="wf-status running" style={{ background: '#dbeafe', color: '#1e40af', fontSize: '11px', fontWeight: 600, padding: '4px 8px', borderRadius: '20px', textTransform: 'uppercase' }}>Running</span>
                    </div>
                    <div className="wf-title" style={{ fontSize: '17px', fontWeight: 600, color: '#1e293b', marginBottom: '6px' }}>Full Regression</div>
                    <div className="wf-desc" style={{ color: '#64748b', fontSize: '14px', lineHeight: 1.5, marginBottom: '20px', height: '42px', overflow: 'hidden' }}>Comprehensive end-to-end testing of all user flows.</div>
                    <div className="wf-meta" style={{ display: 'flex', gap: '16px', marginBottom: '20px', fontSize: '13px', color: '#94a3b8' }}>
                        <div className="wf-meta-item" style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>⏱️ 45m</div>
                        <div className="wf-meta-item" style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>⚡ High Cost</div>
                    </div>
                    <button className="run-btn" disabled style={{ width: '100%', background: 'white', border: '1px solid #cbd5e1', color: '#334155', padding: '10px', borderRadius: '8px', fontWeight: 600, opacity: 0.6, cursor: 'default', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '8px' }}>Running...</button>
                </div>

                {/* Workflow 4 */}
                <div className="workflow-card" style={{ background: 'white', border: '1px solid #e2e8f0', borderRadius: '12px', padding: '24px', transition: 'all 0.2s' }}>
                    <div className="wf-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '16px' }}>
                        <div className="wf-icon" style={{ width: '44px', height: '44px', background: '#f1f5f9', color: '#475569', borderRadius: '10px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '22px' }}>📊</div>
                        <span className="wf-status ready" style={{ background: '#dcfce7', color: '#166534', fontSize: '11px', fontWeight: 600, padding: '4px 8px', borderRadius: '20px', textTransform: 'uppercase' }}>Ready</span>
                    </div>
                    <div className="wf-title" style={{ fontSize: '17px', fontWeight: 600, color: '#1e293b', marginBottom: '6px' }}>Performance Benchmark</div>
                    <div className="wf-desc" style={{ color: '#64748b', fontSize: '14px', lineHeight: 1.5, marginBottom: '20px', height: '42px', overflow: 'hidden' }}>Latency and throughput testing under load.</div>
                    <div className="wf-meta" style={{ display: 'flex', gap: '16px', marginBottom: '20px', fontSize: '13px', color: '#94a3b8' }}>
                        <div className="wf-meta-item" style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>⏱️ 20m</div>
                        <div className="wf-meta-item" style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>⚡ High Cost</div>
                    </div>
                    <button 
                        className="run-btn" 
                        onClick={() => handleRunWorkflow('benchmark', 'Performance Benchmark')}
                        disabled={runningWorkflows.has('benchmark')}
                        style={{ 
                            width: '100%', 
                            background: runningWorkflows.has('benchmark') ? '#f1f5f9' : 'white', 
                            border: '1px solid #cbd5e1', 
                            color: runningWorkflows.has('benchmark') ? '#94a3b8' : '#334155', 
                            padding: '10px', 
                            borderRadius: '8px', 
                            fontWeight: 600, 
                            cursor: runningWorkflows.has('benchmark') ? 'not-allowed' : 'pointer', 
                            display: 'flex', 
                            alignItems: 'center', 
                            justifyContent: 'center', 
                            gap: '8px' 
                        }}
                    >
                        {runningWorkflows.has('benchmark') ? '⏳ Running...' : '▶ Run Benchmark'}
                    </button>
                </div>
            </div>

            <style jsx>{`
        @keyframes spin {
          to { transform: rotate(360deg); }
        }
      `}</style>
        </>
    );
}
