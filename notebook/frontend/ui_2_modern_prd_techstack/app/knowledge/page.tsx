"use client";

import { useState } from 'react';
import { useProjectData } from '@/hooks/useProjectData';

export default function Knowledge() {
    const { project } = useProjectData();
    const [searchQuery, setSearchQuery] = useState('');
    const projectName = project?.project_metadata?.name || "ChatEval Validation Project";

    const handleSearch = (e: React.FormEvent) => {
        e.preventDefault();
        if (searchQuery.trim()) {
            alert(`Search functionality: Searching for "${searchQuery}". In a full implementation, this would search across documentation, guidelines, and reports.`);
        }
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
                    <h1 className="page-title">Knowledge Hub</h1>
                    <p className="page-subtitle">Unified project documentation and validation guidelines</p>
                </div>
            </div>

            <div className="search-area" style={{ background: 'white', padding: '40px', borderRadius: '12px', border: '1px solid #e2e8f0', marginBottom: '30px', textAlign: 'center' }}>
                <h2 style={{ fontSize: '24px', color: '#1e293b', marginBottom: '8px' }}>What are you looking for?</h2>
                <p style={{ color: '#64748b', marginBottom: '24px' }}>Search across specs, methods, and results</p>
                <form onSubmit={handleSearch} className="search-input-wrapper" style={{ position: 'relative', maxWidth: '600px', margin: '0 auto' }}>
                    <span className="search-icon" style={{ position: 'absolute', left: '16px', top: '50%', transform: 'translateY(-50%)', color: '#94a3b8', fontSize: '20px', pointerEvents: 'none' }}>🔍</span>
                    <input 
                        type="text" 
                        className="search-input" 
                        placeholder="Search guidelines, test cases, or decisions..." 
                        value={searchQuery}
                        onChange={(e) => setSearchQuery(e.target.value)}
                        style={{ width: '100%', padding: '16px 20px 16px 50px', border: '2px solid #e2e8f0', borderRadius: '12px', fontSize: '16px', outline: 'none', transition: 'border-color 0.2s' }}
                        onFocus={(e) => e.target.style.borderColor = '#059669'}
                        onBlur={(e) => e.target.style.borderColor = '#e2e8f0'}
                    />
                </form>
            </div>

            <div className="knowledge-grid" style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '24px' }}>
                {/* Category 1 */}
                <div className="category-card" style={{ background: 'white', border: '1px solid #e2e8f0', borderRadius: '12px', padding: '24px', transition: 'all 0.2s' }}>
                    <div className="cat-icon" style={{ width: '48px', height: '48px', background: '#f0fdf4', color: '#059669', borderRadius: '10px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '24px', marginBottom: '16px' }}>📋</div>
                    <div className="cat-title" style={{ fontSize: '18px', fontWeight: 600, color: '#1e293b', marginBottom: '8px' }}>Methodology</div>
                    <div className="cat-desc" style={{ color: '#64748b', fontSize: '14px', lineHeight: 1.6, marginBottom: '16px' }}>Standard operating procedures for validation and testing.</div>
                    <ul className="doc-list" style={{ listStyle: 'none', padding: 0, margin: 0 }}>
                        <li><a href="#" className="doc-item" style={{ display: 'block', padding: '8px 0', color: '#475569', fontSize: '14px', textDecoration: 'none', borderBottom: '1px solid #f1f5f9', transition: 'color 0.2s' }}>Validation Framework Overview</a></li>
                        <li><a href="#" className="doc-item" style={{ display: 'block', padding: '8px 0', color: '#475569', fontSize: '14px', textDecoration: 'none', borderBottom: '1px solid #f1f5f9', transition: 'color 0.2s' }}>Test Case Design Guidelines</a></li>
                        <li><a href="#" className="doc-item" style={{ display: 'block', padding: '8px 0', color: '#475569', fontSize: '14px', textDecoration: 'none', borderBottom: '1px solid #f1f5f9', transition: 'color 0.2s' }}>Severity Classification Guide</a></li>
                    </ul>
                </div>

                {/* Category 2 */}
                <div className="category-card" style={{ background: 'white', border: '1px solid #e2e8f0', borderRadius: '12px', padding: '24px', transition: 'all 0.2s' }}>
                    <div className="cat-icon" style={{ width: '48px', height: '48px', background: '#f0fdf4', color: '#059669', borderRadius: '10px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '24px', marginBottom: '16px' }}>🛡️</div>
                    <div className="cat-title" style={{ fontSize: '18px', fontWeight: 600, color: '#1e293b', marginBottom: '8px' }}>Guardrails</div>
                    <div className="cat-desc" style={{ color: '#64748b', fontSize: '14px', lineHeight: 1.6, marginBottom: '16px' }}>Specifications for safety, PII, and compliance checks.</div>
                    <ul className="doc-list" style={{ listStyle: 'none', padding: 0, margin: 0 }}>
                        <li><a href="#" className="doc-item" style={{ display: 'block', padding: '8px 0', color: '#475569', fontSize: '14px', textDecoration: 'none', borderBottom: '1px solid #f1f5f9', transition: 'color 0.2s' }}>PII Detection Rules</a></li>
                        <li><a href="#" className="doc-item" style={{ display: 'block', padding: '8px 0', color: '#475569', fontSize: '14px', textDecoration: 'none', borderBottom: '1px solid #f1f5f9', transition: 'color 0.2s' }}>Toxicity Filter Configuration</a></li>
                        <li><a href="#" className="doc-item" style={{ display: 'block', padding: '8px 0', color: '#475569', fontSize: '14px', textDecoration: 'none', borderBottom: '1px solid #f1f5f9', transition: 'color 0.2s' }}>Factuality Verification Specs</a></li>
                    </ul>
                </div>

                {/* Category 3 */}
                <div className="category-card" style={{ background: 'white', border: '1px solid #e2e8f0', borderRadius: '12px', padding: '24px', transition: 'all 0.2s' }}>
                    <div className="cat-icon" style={{ width: '48px', height: '48px', background: '#f0fdf4', color: '#059669', borderRadius: '10px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '24px', marginBottom: '16px' }}>🔌</div>
                    <div className="cat-title" style={{ fontSize: '18px', fontWeight: 600, color: '#1e293b', marginBottom: '8px' }}>Integrations</div>
                    <div className="cat-desc" style={{ color: '#64748b', fontSize: '14px', lineHeight: 1.6, marginBottom: '16px' }}>API documentation and external system connections.</div>
                    <ul className="doc-list" style={{ listStyle: 'none', padding: 0, margin: 0 }}>
                        <li><a href="#" className="doc-item" style={{ display: 'block', padding: '8px 0', color: '#475569', fontSize: '14px', textDecoration: 'none', borderBottom: '1px solid #f1f5f9', transition: 'color 0.2s' }}>API Gateway Validations</a></li>
                        <li><a href="#" className="doc-item" style={{ display: 'block', padding: '8px 0', color: '#475569', fontSize: '14px', textDecoration: 'none', borderBottom: '1px solid #f1f5f9', transition: 'color 0.2s' }}>RAG Knowledge Base Schema</a></li>
                    </ul>
                </div>

                {/* Recent Docs */}
                <div className="recent-section" style={{ gridColumn: 'span 3', marginTop: '20px' }}>
                    <div className="section-title" style={{ fontSize: '16px', fontWeight: 600, color: '#1e293b', marginBottom: '16px' }}>Recently Updated</div>
                    <div style={{ background: 'white', border: '1px solid #e2e8f0', borderRadius: '12px', overflow: 'hidden' }}>
                        <table style={{ width: '100%', borderCollapse: 'collapse' }}>
                            <thead>
                                <tr style={{ background: '#f8fafc', borderBottom: '1px solid #e2e8f0' }}>
                                    <th style={{ textAlign: 'left', padding: '12px 20px', fontWeight: 600, color: '#64748b', fontSize: '13px' }}>Document</th>
                                    <th style={{ textAlign: 'left', padding: '12px 20px', fontWeight: 600, color: '#64748b', fontSize: '13px' }}>Author</th>
                                    <th style={{ textAlign: 'left', padding: '12px 20px', fontWeight: 600, color: '#64748b', fontSize: '13px' }}>Updated</th>
                                </tr>
                            </thead>
                            <tbody>
                                <tr style={{ borderBottom: '1px solid #f1f5f9' }}>
                                    <td style={{ padding: '12px 20px', color: '#334155', fontSize: '14px' }}>Q4 Validation Plan</td>
                                    <td style={{ padding: '12px 20px', color: '#64748b', fontSize: '14px' }}>Sarah Chen</td>
                                    <td style={{ padding: '12px 20px', color: '#64748b', fontSize: '14px' }}>2 hours ago</td>
                                </tr>
                                <tr>
                                    <td style={{ padding: '12px 20px', color: '#334155', fontSize: '14px' }}>Risk Assessment V2.1</td>
                                    <td style={{ padding: '12px 20px', color: '#64748b', fontSize: '14px' }}>Alex Kim</td>
                                    <td style={{ padding: '12px 20px', color: '#64748b', fontSize: '14px' }}>Yesterday</td>
                                </tr>
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>
        </>
    );
}
