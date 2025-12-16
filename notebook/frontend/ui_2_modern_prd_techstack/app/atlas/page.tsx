"use client";

import { useState } from 'react';
import { useProjectData } from '@/hooks/useProjectData';

export default function Atlas() {
    const { project } = useProjectData();
    const [activeTab, setActiveTab] = useState('overview');
    const projectName = project?.project_metadata?.name || "ChatEval Validation Project";

    const handleEditContext = () => {
        alert('Edit Context: This would open an editor to modify project context, architecture, and documentation. In a full implementation, changes would be saved to the context ledger.');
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
                    <h1 className="page-title">Project Atlas</h1>
                    <p className="page-subtitle">Central intelligence for project context, architecture, and onboarding</p>
                </div>
                <div className="header-actions">
                    <button 
                        className="quick-action-btn primary"
                        onClick={handleEditContext}
                    >
                        <span className="action-icon">✏️</span>
                        <span>Edit Context</span>
                    </button>
                </div>
            </div>

            <div className="tabs-nav" style={{ display: 'flex', gap: '20px', borderBottom: '2px solid #f0f0f0', marginBottom: '30px' }}>
                {['overview', 'architecture', 'codebase', 'glossary'].map((tab) => (
                    <div
                        key={tab}
                        className={`tab-link ${activeTab === tab ? 'active' : ''}`}
                        onClick={() => setActiveTab(tab)}
                        style={{
                            padding: '12px 0',
                            color: activeTab === tab ? '#059669' : '#64748b',
                            fontWeight: 500,
                            fontSize: '15px',
                            cursor: 'pointer',
                            borderBottom: `2px solid ${activeTab === tab ? '#059669' : 'transparent'}`,
                            marginBottom: '-2px',
                            textTransform: 'capitalize'
                        }}
                    >
                        {tab}
                    </div>
                ))}
            </div>

            <div className="tab-content">
                {activeTab === 'overview' && (
                    <div className="tab-pane active" style={{ animation: 'fadeIn 0.3s ease' }}>
                        <div className="highlight-box" style={{ background: '#f0fdf4', border: '1px solid #bbf7d0', borderRadius: '8px', padding: '16px', color: '#166534', fontSize: '14px', lineHeight: 1.6, marginBottom: '20px' }}>
                            <strong>🎯 Project Goal:</strong> Validate a multi-agent customer service AI system to ensure it
                            meets accuracy, safety, and compliance requirements before production deployment.
                        </div>

                        <div className="card-grid" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '24px', marginBottom: '30px' }}>
                            <div className="modern-card" style={{ background: 'white', borderRadius: '12px', border: '1px solid #e2e8f0', padding: '24px', boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.01)' }}>
                                <div className="card-title" style={{ fontSize: '18px', fontWeight: 600, color: '#1e293b', marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '10px' }}>📦 Scope Definition</div>
                                <h4 style={{ color: '#059669', marginBottom: '8px', fontSize: '14px' }}>In Scope</h4>
                                <ul style={{ color: '#64748b', fontSize: '14px', marginBottom: '16px', paddingLeft: '20px' }}>
                                    <li>Functional validation of agent workflows</li>
                                    <li>Safety and guardrail testing</li>
                                    <li>Performance benchmarks</li>
                                    <li>Privacy regulation compliance</li>
                                </ul>
                                <h4 style={{ color: '#dc2626', marginBottom: '8px', fontSize: '14px' }}>Out of Scope</h4>
                                <ul style={{ color: '#64748b', fontSize: '14px', paddingLeft: '20px' }}>
                                    <li>Training new models</li>
                                    <li>Infrastructure provisioning</li>
                                    <li>Marketing strategy</li>
                                </ul>
                            </div>

                            <div className="modern-card" style={{ background: 'white', borderRadius: '12px', border: '1px solid #e2e8f0', padding: '24px', boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.01)' }}>
                                <div className="card-title" style={{ fontSize: '18px', fontWeight: 600, color: '#1e293b', marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '10px' }}>👥 Key Stakeholders</div>
                                <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                                    <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                                        <div className="user-avatar" style={{ width: '32px', height: '32px', fontSize: '12px', borderRadius: '50%', background: 'linear-gradient(135deg, #059669, #10b981)', color: 'white', display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 600 }}>SC</div>
                                        <div>
                                            <div style={{ fontWeight: 500, fontSize: '14px', color: '#1e293b' }}>Sarah Chen</div>
                                            <div style={{ color: '#94a3b8', fontSize: '12px' }}>Product Owner</div>
                                        </div>
                                    </div>
                                    <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                                        <div className="user-avatar" style={{ width: '32px', height: '32px', fontSize: '12px', borderRadius: '50%', background: 'linear-gradient(135deg, #059669, #10b981)', color: 'white', display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 600 }}>AK</div>
                                        <div>
                                            <div style={{ fontWeight: 500, fontSize: '14px', color: '#1e293b' }}>Alex Kim</div>
                                            <div style={{ color: '#94a3b8', fontSize: '12px' }}>Lead Validator</div>
                                        </div>
                                    </div>
                                    <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                                        <div className="user-avatar" style={{ width: '32px', height: '32px', fontSize: '12px', borderRadius: '50%', background: 'linear-gradient(135deg, #059669, #10b981)', color: 'white', display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 600 }}>MJ</div>
                                        <div>
                                            <div style={{ fontWeight: 500, fontSize: '14px', color: '#1e293b' }}>Mike Johnson</div>
                                            <div style={{ color: '#94a3b8', fontSize: '12px' }}>Tech Lead</div>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                )}

                {activeTab === 'architecture' && (
                    <div className="tab-pane active" style={{ animation: 'fadeIn 0.3s ease' }}>
                        <div className="modern-card" style={{ background: 'white', borderRadius: '12px', border: '1px solid #e2e8f0', padding: '24px', boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.01)' }}>
                            <div className="card-title" style={{ fontSize: '18px', fontWeight: 600, color: '#1e293b', marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '10px' }}>🏗️ System Architecture</div>
                            <div className="arch-diagram" style={{ background: '#f8fafc', border: '2px dashed #cbd5e1', borderRadius: '12px', height: '400px', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', color: '#64748b' }}>
                                <div style={{ fontSize: '64px', marginBottom: '16px', opacity: 0.5 }}>💠</div>
                                <div style={{ fontWeight: 600, color: '#475569' }}>Interactive Architecture Diagram</div>
                                <div style={{ fontSize: '13px', color: '#94a3b8', marginTop: '8px' }}>Click to explore components and data flows</div>
                            </div>
                        </div>
                    </div>
                )}

                {activeTab === 'codebase' && (
                    <div className="tab-pane active" style={{ animation: 'fadeIn 0.3s ease' }}>
                        <div className="card-grid" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '24px', marginBottom: '30px' }}>
                            <div className="modern-card" style={{ background: 'white', borderRadius: '12px', border: '1px solid #e2e8f0', padding: '24px', boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.01)' }}>
                                <div className="card-title" style={{ fontSize: '18px', fontWeight: 600, color: '#1e293b', marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '10px' }}>📁 Repository Structure</div>
                                <div className="code-tree" style={{ fontFamily: '"JetBrains Mono", "Fira Code", monospace', fontSize: '13px', color: '#334155', background: '#f8fafc', padding: '20px', borderRadius: '8px', border: '1px solid #e2e8f0' }}>
                                    <div className="tree-line" style={{ padding: '4px 0', cursor: 'pointer' }}>customer-service-ai/</div>
                                    <div className="tree-line" style={{ padding: '4px 0', cursor: 'pointer' }}>├── agents/</div>
                                    <div className="tree-line" style={{ padding: '4px 0', cursor: 'pointer' }}>│ ├── intent_classifier.py</div>
                                    <div className="tree-line" style={{ padding: '4px 0', cursor: 'pointer' }}>│ ├── router.py</div>
                                    <div className="tree-line" style={{ padding: '4px 0', cursor: 'pointer' }}>│ └── specialized/</div>
                                    <div className="tree-line" style={{ padding: '4px 0', cursor: 'pointer' }}>├── guardrails/</div>
                                    <div className="tree-line" style={{ padding: '4px 0', cursor: 'pointer' }}>│ ├── pii_detector.py</div>
                                    <div className="tree-line" style={{ padding: '4px 0', cursor: 'pointer' }}>│ └── toxicity_filter.py</div>
                                    <div className="tree-line" style={{ padding: '4px 0', cursor: 'pointer' }}>└── validation/</div>
                                    <div className="tree-line" style={{ padding: '4px 0', cursor: 'pointer' }}> ├── suites/</div>
                                    <div className="tree-line" style={{ padding: '4px 0', cursor: 'pointer' }}> └── scenarios.yaml</div>
                                </div>
                            </div>
                        </div>
                    </div>
                )}

                {activeTab === 'glossary' && (
                    <div className="tab-pane active" style={{ animation: 'fadeIn 0.3s ease' }}>
                        <div className="modern-card" style={{ background: 'white', borderRadius: '12px', border: '1px solid #e2e8f0', padding: '24px', boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.01)' }}>
                            <div className="card-title" style={{ fontSize: '18px', fontWeight: 600, color: '#1e293b', marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '10px' }}>📚 Glossary & Terms</div>
                            <div className="glossary-item" style={{ borderBottom: '1px solid #f1f5f9', padding: '16px 0' }}>
                                <div className="term" style={{ color: '#059669', fontWeight: 600, fontSize: '15px', marginBottom: '4px' }}>Intent Classification</div>
                                <div className="definition" style={{ color: '#64748b', fontSize: '14px', lineHeight: 1.6 }}>The method of categorizing incoming user queries into predefined types to route them to the correct specialist agent.</div>
                            </div>
                            <div className="glossary-item" style={{ borderBottom: '1px solid #f1f5f9', padding: '16px 0' }}>
                                <div className="term" style={{ color: '#059669', fontWeight: 600, fontSize: '15px', marginBottom: '4px' }}>RAG (Retrieval-Augmented Generation)</div>
                                <div className="definition" style={{ color: '#64748b', fontSize: '14px', lineHeight: 1.6 }}>Enhancing LLM responses by retrieving relevant documents from the knowledge base (Pinecone) before generation.</div>
                            </div>
                            <div className="glossary-item" style={{ borderBottom: 'none', padding: '16px 0' }}>
                                <div className="term" style={{ color: '#059669', fontWeight: 600, fontSize: '15px', marginBottom: '4px' }}>Guardrails</div>
                                <div className="definition" style={{ color: '#64748b', fontSize: '14px', lineHeight: 1.6 }}>Safety layer that intercepts inputs and outputs to check for PII, toxicity, and hallucinations.</div>
                            </div>
                        </div>
                    </div>
                )}
            </div>
        </>
    );
}
