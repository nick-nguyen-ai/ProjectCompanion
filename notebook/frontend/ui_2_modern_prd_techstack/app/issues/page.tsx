"use client";

import { useState } from 'react';
import { useIssues } from '@/hooks/useIssues';
import { useProjectData } from '@/hooks/useProjectData';
import { Issue } from '@/types';

function formatDate(dateStr?: string): string {
  if (!dateStr) return 'No date';
  const date = new Date(dateStr);
  return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
}

export default function Issues() {
    const { issues, stats, loading } = useIssues();
    const { project } = useProjectData();
    const [selectedIssue, setSelectedIssue] = useState<Issue | null>(null);
    const [filter, setFilter] = useState<'all' | 'open' | 'closed'>('open');

    const projectName = project?.project_metadata?.name || "ChatEval Validation Project";

    if (loading) {
        return (
            <div style={{ padding: '40px', textAlign: 'center' }}>
                <div>Loading issues...</div>
            </div>
        );
    }

    const filteredIssues = issues.filter(issue => {
        if (filter === 'open') return issue.Status === 'Open';
        if (filter === 'closed') return issue.Status === 'Closed';
        return true;
    });

    const displayIssue = selectedIssue || filteredIssues[0] || null;

    return (
        <>
            <div className="page-header">
                <div className="header-content">
                    <div className="breadcrumb">
                        <span>Projects</span>
                        <span className="separator">/</span>
                        <span className="current">{projectName}</span>
                    </div>
                    <h1 className="page-title">Issues & Remediation</h1>
                    <p className="page-subtitle">Track defects and execute remediation playbooks</p>
                </div>
            </div>

            <div className="issues-layout" style={{ display: 'grid', gridTemplateColumns: '400px 1fr', gap: '24px', height: 'calc(100vh - 180px)' }}>
                {/* Sidebar */}
                <div className="issues-sidebar" style={{ background: 'white', border: '1px solid #e2e8f0', borderRadius: '12px', display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
                    <div className="sidebar-filters" style={{ padding: '16px', borderBottom: '1px solid #f1f5f9', display: 'flex', gap: '8px' }}>
                        <button 
                            className={`filter-btn ${filter === 'open' ? 'active' : ''}`}
                            onClick={() => setFilter('open')}
                            style={{ 
                                padding: '6px 12px', 
                                borderRadius: '6px', 
                                border: filter === 'open' ? '1px solid #bbf7d0' : '1px solid #e2e8f0', 
                                background: filter === 'open' ? '#f0fdf4' : 'white', 
                                color: filter === 'open' ? '#059669' : '#64748b', 
                                fontSize: '13px', 
                                cursor: 'pointer', 
                                fontWeight: filter === 'open' ? 500 : 400 
                            }}
                        >
                            Open ({stats?.open || 0})
                        </button>
                        <button 
                            className={`filter-btn ${filter === 'closed' ? 'active' : ''}`}
                            onClick={() => setFilter('closed')}
                            style={{ 
                                padding: '6px 12px', 
                                borderRadius: '6px', 
                                border: filter === 'closed' ? '1px solid #bbf7d0' : '1px solid #e2e8f0', 
                                background: filter === 'closed' ? '#f0fdf4' : 'white', 
                                color: filter === 'closed' ? '#059669' : '#64748b', 
                                fontSize: '13px', 
                                cursor: 'pointer' 
                            }}
                        >
                            Closed ({stats?.closed || 0})
                        </button>
                        <button 
                            className={`filter-btn ${filter === 'all' ? 'active' : ''}`}
                            onClick={() => setFilter('all')}
                            style={{ 
                                padding: '6px 12px', 
                                borderRadius: '6px', 
                                border: filter === 'all' ? '1px solid #bbf7d0' : '1px solid #e2e8f0', 
                                background: filter === 'all' ? '#f0fdf4' : 'white', 
                                color: filter === 'all' ? '#059669' : '#64748b', 
                                fontSize: '13px', 
                                cursor: 'pointer' 
                            }}
                        >
                            All ({stats?.total || 0})
                        </button>
                    </div>
                    <div className="issues-list-scroll" style={{ flex: 1, overflowY: 'auto' }}>
                        {filteredIssues.length > 0 ? (
                            filteredIssues.map((issue) => {
                                const isSelected = displayIssue?.Issue_ID === issue.Issue_ID;
                                const severityColor = issue.Severity === 'High' ? '#dc2626' : 
                                                    issue.Severity === 'Medium' ? '#f59e0b' : '#3b82f6';
                                
                                return (
                                    <div 
                                        key={issue.Issue_ID}
                                        className="issue-list-item"
                                        onClick={() => setSelectedIssue(issue)}
                                        style={{ 
                                            padding: '16px', 
                                            borderBottom: '1px solid #f1f5f9', 
                                            cursor: 'pointer', 
                                            transition: 'background 0.2s', 
                                            background: isSelected ? '#f0fdf4' : 'white',
                                            borderLeft: isSelected ? '3px solid #059669' : '3px solid transparent'
                                        }}
                                    >
                                        <div className="item-header" style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '6px' }}>
                                            <span className="item-id" style={{ fontSize: '12px', color: '#94a3b8', fontFamily: 'monospace' }}>#{issue.Issue_ID}</span>
                                            <div className="severity-dot" style={{ width: '8px', height: '8px', borderRadius: '50%', background: severityColor }}></div>
                                        </div>
                                        <div className="item-title" style={{ fontSize: '14px', fontWeight: 600, color: '#334155', marginBottom: '6px', lineHeight: 1.4 }}>
                                            {issue.Title}
                                        </div>
                                        <div className="item-footer" style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px', color: '#64748b' }}>
                                            <span>{issue.Category}</span>
                                            <span>{issue.Discovered_Date ? formatDate(issue.Discovered_Date) : 'No date'}</span>
                                        </div>
                                    </div>
                                );
                            })
                        ) : (
                            <div style={{ padding: '20px', color: '#64748b', textAlign: 'center' }}>
                                No issues found
                            </div>
                        )}
                    </div>
                </div>

                {/* Detail View */}
                {displayIssue ? (
                    <div className="issue-detail" style={{ background: 'white', border: '1px solid #e2e8f0', borderRadius: '12px', padding: '32px', overflowY: 'auto' }}>
                        <div className="detail-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '24px', paddingBottom: '24px', borderBottom: '1px solid #f1f5f9' }}>
                            <div className="detail-title">
                                <h2 style={{ margin: '0 0 8px 0', color: '#1e293b', fontSize: '20px' }}>{displayIssue.Title}</h2>
                                <div className="detail-meta" style={{ display: 'flex', gap: '16px', fontSize: '13px', color: '#64748b' }}>
                                    <span>#{displayIssue.Issue_ID}</span>
                                    <span>Opened by {displayIssue.Reporter}</span>
                                    <span>{displayIssue.Discovered_Date ? formatDate(displayIssue.Discovered_Date) : 'No date'}</span>
                                </div>
                            </div>
                            <div 
                                className={`status-pill status-${displayIssue.Status.toLowerCase()}`}
                                style={{ 
                                    padding: '4px 12px', 
                                    borderRadius: '20px', 
                                    fontSize: '12px', 
                                    fontWeight: 600, 
                                    textTransform: 'uppercase', 
                                    background: displayIssue.Status === 'Open' ? '#fee2e2' : '#dcfce7', 
                                    color: displayIssue.Status === 'Open' ? '#991b1b' : '#166534' 
                                }}
                            >
                                {displayIssue.Status}
                            </div>
                        </div>

                        <div style={{ marginBottom: '24px' }}>
                            <h3 style={{ fontSize: '14px', color: '#1e293b', marginBottom: '8px' }}>Description</h3>
                            <p style={{ fontSize: '14px', color: '#475569', lineHeight: 1.6 }}>{displayIssue.Description}</p>
                        </div>

                        {displayIssue.Impact && (
                            <div style={{ marginBottom: '24px' }}>
                                <h3 style={{ fontSize: '14px', color: '#1e293b', marginBottom: '8px' }}>Impact</h3>
                                <p style={{ fontSize: '14px', color: '#475569', lineHeight: 1.6 }}>{displayIssue.Impact}</p>
                            </div>
                        )}

                        {displayIssue.Recommendation && (
                            <div className="playbook-card" style={{ background: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: '8px', padding: '20px', marginTop: '24px' }}>
                                <div className="playbook-title" style={{ fontSize: '14px', fontWeight: 600, color: '#1e293b', marginBottom: '12px', display: 'flex', alignItems: 'center', gap: '8px' }}>
                                    <span>📖 Recommendation</span>
                                </div>
                                <p style={{ fontSize: '14px', color: '#475569', lineHeight: 1.6 }}>{displayIssue.Recommendation}</p>
                                {displayIssue.Location && (
                                    <div style={{ marginTop: '12px', fontSize: '12px', color: '#64748b', fontFamily: 'monospace' }}>
                                        Location: {displayIssue.Location}
                                    </div>
                                )}
                            </div>
                        )}
                    </div>
                ) : (
                    <div className="issue-detail" style={{ background: 'white', border: '1px solid #e2e8f0', borderRadius: '12px', padding: '32px', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#64748b' }}>
                        Select an issue to view details
                    </div>
                )}
            </div>
        </>
    );
}
