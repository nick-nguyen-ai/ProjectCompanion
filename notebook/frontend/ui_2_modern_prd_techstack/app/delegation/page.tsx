"use client";

import { useState } from 'react';
import { useProjectData } from '@/hooks/useProjectData';

export default function Delegation() {
    const { project } = useProjectData();
    const projectName = project?.project_metadata?.name || "ChatEval Validation Project";

    const handleAutoAssign = () => {
        alert('Auto-Assign: This would automatically assign pending tasks to team members based on their skills and current workload.');
    };

    const handleAssignTask = (memberName: string) => {
        alert(`Assign Task: This would open a task assignment dialog for ${memberName}. You can select from pending tasks and assign them based on skills.`);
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
                    <h1 className="page-title">Skill-Based Delegation</h1>
                    <p className="page-subtitle">Manage team workload and skills distribution</p>
                </div>
                <div className="header-actions">
                    <button 
                        className="quick-action-btn primary"
                        onClick={handleAutoAssign}
                    >
                        <span className="action-icon">🤖</span>
                        <span>Auto-Assign</span>
                    </button>
                </div>
            </div>

            <div className="delegation-grid" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))', gap: '24px' }}>
                {/* Member 1 */}
                <div className="member-card" style={{ background: 'white', border: '1px solid #e2e8f0', borderRadius: '12px', padding: '24px', display: 'flex', flexDirection: 'column' }}>
                    <div className="member-header" style={{ display: 'flex', alignItems: 'center', gap: '16px', marginBottom: '20px' }}>
                        <div className="large-avatar" style={{ width: '56px', height: '56px', borderRadius: '50%', background: '#f1f5f9', color: '#64748b', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '20px', fontWeight: 600 }}>AK</div>
                        <div className="member-info">
                            <h3 style={{ margin: '0 0 4px 0', color: '#1e293b', fontSize: '16px' }}>Alex Kim</h3>
                            <div className="member-role" style={{ fontSize: '13px', color: '#64748b' }}>Lead Validator</div>
                        </div>
                    </div>
                    <div className="skill-tags" style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', marginBottom: '24px' }}>
                        <span className="skill-tag" style={{ background: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: '6px', padding: '4px 8px', fontSize: '12px', color: '#475569' }}>LLM Eval</span>
                        <span className="skill-tag" style={{ background: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: '6px', padding: '4px 8px', fontSize: '12px', color: '#475569' }}>Python</span>
                        <span className="skill-tag" style={{ background: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: '6px', padding: '4px 8px', fontSize: '12px', color: '#475569' }}>Guardrails</span>
                    </div>
                    <div className="workload-section" style={{ marginTop: 'auto' }}>
                        <div className="workload-header" style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px', fontSize: '13px', fontWeight: 500 }}>
                            <span>Capacity</span>
                            <span style={{ color: '#f59e0b' }}>85%</span>
                        </div>
                        <div className="workload-meter" style={{ height: '8px', background: '#f1f5f9', borderRadius: '4px', overflow: 'hidden', marginBottom: '8px' }}>
                            <div className="meter-fill high" style={{ height: '100%', background: '#f59e0b', borderRadius: '4px', width: '85%' }}></div>
                        </div>
                        <div className="current-task" style={{ fontSize: '13px', color: '#64748b', background: '#f8fafc', padding: '12px', borderRadius: '8px', marginTop: '12px', borderLeft: '3px solid #059669' }}>
                            <strong>Focus:</strong> Implementation of rate-limiting guardrails and stress testing.
                        </div>
                        <button 
                            className="delegate-btn" 
                            onClick={() => handleAssignTask('Alex Kim')}
                            style={{ width: '100%', marginTop: '16px', padding: '10px', border: '1px solid #cbd5e1', background: 'white', borderRadius: '8px', color: '#334155', fontWeight: 600, cursor: 'pointer', transition: 'all 0.2s' }}
                            onMouseEnter={(e) => {
                                e.currentTarget.style.borderColor = '#059669';
                                e.currentTarget.style.color = '#059669';
                            }}
                            onMouseLeave={(e) => {
                                e.currentTarget.style.borderColor = '#cbd5e1';
                                e.currentTarget.style.color = '#334155';
                            }}
                        >
                            Assign Task
                        </button>
                    </div>
                </div>

                {/* Member 2 */}
                <div className="member-card" style={{ background: 'white', border: '1px solid #e2e8f0', borderRadius: '12px', padding: '24px', display: 'flex', flexDirection: 'column' }}>
                    <div className="member-header" style={{ display: 'flex', alignItems: 'center', gap: '16px', marginBottom: '20px' }}>
                        <div className="large-avatar" style={{ width: '56px', height: '56px', borderRadius: '50%', background: '#f1f5f9', color: '#64748b', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '20px', fontWeight: 600 }}>LP</div>
                        <div className="member-info">
                            <h3 style={{ margin: '0 0 4px 0', color: '#1e293b', fontSize: '16px' }}>Lisa Park</h3>
                            <div className="member-role" style={{ fontSize: '13px', color: '#64748b' }}>Data Scientist</div>
                        </div>
                    </div>
                    <div className="skill-tags" style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', marginBottom: '24px' }}>
                        <span className="skill-tag" style={{ background: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: '6px', padding: '4px 8px', fontSize: '12px', color: '#475569' }}>Statistics</span>
                        <span className="skill-tag" style={{ background: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: '6px', padding: '4px 8px', fontSize: '12px', color: '#475569' }}>Data Analysis</span>
                        <span className="skill-tag" style={{ background: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: '6px', padding: '4px 8px', fontSize: '12px', color: '#475569' }}>Visualization</span>
                    </div>
                    <div className="workload-section" style={{ marginTop: 'auto' }}>
                        <div className="workload-header" style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px', fontSize: '13px', fontWeight: 500 }}>
                            <span>Capacity</span>
                            <span style={{ color: '#059669' }}>60%</span>
                        </div>
                        <div className="workload-meter" style={{ height: '8px', background: '#f1f5f9', borderRadius: '4px', overflow: 'hidden', marginBottom: '8px' }}>
                            <div className="meter-fill" style={{ height: '100%', background: '#059669', borderRadius: '4px', width: '60%' }}></div>
                        </div>
                        <div className="current-task" style={{ fontSize: '13px', color: '#64748b', background: '#f8fafc', padding: '12px', borderRadius: '8px', marginTop: '12px', borderLeft: '3px solid #059669' }}>
                            <strong>Focus:</strong> Analyzing sentiment drift in Q4 chat logs.
                        </div>
                        <button 
                            className="delegate-btn" 
                            onClick={() => handleAssignTask('Lisa Park')}
                            style={{ width: '100%', marginTop: '16px', padding: '10px', border: '1px solid #cbd5e1', background: 'white', borderRadius: '8px', color: '#334155', fontWeight: 600, cursor: 'pointer', transition: 'all 0.2s' }}
                            onMouseEnter={(e) => {
                                e.currentTarget.style.borderColor = '#059669';
                                e.currentTarget.style.color = '#059669';
                            }}
                            onMouseLeave={(e) => {
                                e.currentTarget.style.borderColor = '#cbd5e1';
                                e.currentTarget.style.color = '#334155';
                            }}
                        >
                            Assign Task
                        </button>
                    </div>
                </div>

                {/* Member 3 */}
                <div className="member-card" style={{ background: 'white', border: '1px solid #e2e8f0', borderRadius: '12px', padding: '24px', display: 'flex', flexDirection: 'column' }}>
                    <div className="member-header" style={{ display: 'flex', alignItems: 'center', gap: '16px', marginBottom: '20px' }}>
                        <div className="large-avatar" style={{ width: '56px', height: '56px', borderRadius: '50%', background: '#f1f5f9', color: '#64748b', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '20px', fontWeight: 600 }}>MJ</div>
                        <div className="member-info">
                            <h3 style={{ margin: '0 0 4px 0', color: '#1e293b', fontSize: '16px' }}>Mike Johnson</h3>
                            <div className="member-role" style={{ fontSize: '13px', color: '#64748b' }}>Tech Lead</div>
                        </div>
                    </div>
                    <div className="skill-tags" style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', marginBottom: '24px' }}>
                        <span className="skill-tag" style={{ background: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: '6px', padding: '4px 8px', fontSize: '12px', color: '#475569' }}>Architecture</span>
                        <span className="skill-tag" style={{ background: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: '6px', padding: '4px 8px', fontSize: '12px', color: '#475569' }}>DevOps</span>
                        <span className="skill-tag" style={{ background: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: '6px', padding: '4px 8px', fontSize: '12px', color: '#475569' }}>Security</span>
                    </div>
                    <div className="workload-section" style={{ marginTop: 'auto' }}>
                        <div className="workload-header" style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px', fontSize: '13px', fontWeight: 500 }}>
                            <span>Capacity</span>
                            <span style={{ color: '#059669' }}>40%</span>
                        </div>
                        <div className="workload-meter" style={{ height: '8px', background: '#f1f5f9', borderRadius: '4px', overflow: 'hidden', marginBottom: '8px' }}>
                            <div className="meter-fill" style={{ height: '100%', background: '#059669', borderRadius: '4px', width: '40%' }}></div>
                        </div>
                        <div className="current-task" style={{ fontSize: '13px', color: '#64748b', background: '#f8fafc', padding: '12px', borderRadius: '8px', marginTop: '12px', borderLeft: '3px solid #059669' }}>
                            <strong>Focus:</strong> Reviewing infrastructure scaling plans.
                        </div>
                        <button 
                            className="delegate-btn" 
                            onClick={() => handleAssignTask('Mike Johnson')}
                            style={{ width: '100%', marginTop: '16px', padding: '10px', border: '1px solid #cbd5e1', background: 'white', borderRadius: '8px', color: '#334155', fontWeight: 600, cursor: 'pointer', transition: 'all 0.2s' }}
                            onMouseEnter={(e) => {
                                e.currentTarget.style.borderColor = '#059669';
                                e.currentTarget.style.color = '#059669';
                            }}
                            onMouseLeave={(e) => {
                                e.currentTarget.style.borderColor = '#cbd5e1';
                                e.currentTarget.style.color = '#334155';
                            }}
                        >
                            Assign Task
                        </button>
                    </div>
                </div>
            </div>
        </>
    );
}
