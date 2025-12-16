"use client";

import { useState } from 'react';
import { useProjectData } from '@/hooks/useProjectData';

export default function Evals() {
    const { project } = useProjectData();
    const [isRunning, setIsRunning] = useState(false);
    const projectName = project?.project_metadata?.name || "ChatEval Validation Project";

    const handleRunSuite = () => {
        setIsRunning(true);
        // Simulate running suite
        setTimeout(() => {
            setIsRunning(false);
            alert('Evaluation suite completed! Check the results below.');
        }, 2000);
    };

    const handleExport = () => {
        // In a real app, this would trigger a download
        alert('Export functionality: This would download evaluation results as CSV/JSON.');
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
                    <h1 className="page-title">Evals Dashboard</h1>
                    <p className="page-subtitle">Metrics, regression testing, and data drift analysis</p>
                </div>
                <div className="header-actions">
                    <button 
                        className="quick-action-btn primary"
                        onClick={handleRunSuite}
                        disabled={isRunning}
                        style={{ opacity: isRunning ? 0.6 : 1, cursor: isRunning ? 'not-allowed' : 'pointer' }}
                    >
                        <span className="action-icon">{isRunning ? '⏳' : '▶️'}</span>
                        <span>{isRunning ? 'Running...' : 'Run Suite'}</span>
                    </button>
                    <button 
                        className="quick-action-btn"
                        onClick={handleExport}
                    >
                        <span className="action-icon">📥</span>
                        <span>Export</span>
                    </button>
                </div>
            </div>

            <div className="metric-row" style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '24px', marginBottom: '24px' }}>
                <div className="metric-tile" style={{ background: 'white', border: '1px solid #e2e8f0', borderRadius: '12px', padding: '20px', display: 'flex', flexDirection: 'column' }}>
                    <span className="metric-label" style={{ fontSize: '13px', color: '#64748b', fontWeight: 500, marginBottom: '8px' }}>Avg Accuracy</span>
                    <span className="metric-val" style={{ fontSize: '24px', fontWeight: 700, color: '#0f172a', marginBottom: '8px' }}>94.2%</span>
                    <div className="metric-trend trend-up" style={{ display: 'flex', alignItems: 'center', gap: '4px', fontSize: '12px', fontWeight: 600, color: '#059669' }}>
                        <span>↑ 1.2%</span>
                        <span style={{ color: '#94a3b8', fontWeight: 500 }}>vs last run</span>
                    </div>
                </div>
                <div className="metric-tile" style={{ background: 'white', border: '1px solid #e2e8f0', borderRadius: '12px', padding: '20px', display: 'flex', flexDirection: 'column' }}>
                    <span className="metric-label" style={{ fontSize: '13px', color: '#64748b', fontWeight: 500, marginBottom: '8px' }}>Hallucination Rate</span>
                    <span className="metric-val" style={{ fontSize: '24px', fontWeight: 700, color: '#0f172a', marginBottom: '8px' }}>1.8%</span>
                    <div className="metric-trend trend-up" style={{ display: 'flex', alignItems: 'center', gap: '4px', fontSize: '12px', fontWeight: 600, color: '#059669' }}>
                        <span>↓ 0.5%</span>
                        <span style={{ color: '#94a3b8', fontWeight: 500 }}>improvement</span>
                    </div>
                </div>
                <div className="metric-tile" style={{ background: 'white', border: '1px solid #e2e8f0', borderRadius: '12px', padding: '20px', display: 'flex', flexDirection: 'column' }}>
                    <span className="metric-label" style={{ fontSize: '13px', color: '#64748b', fontWeight: 500, marginBottom: '8px' }}>Avg Latency</span>
                    <span className="metric-val" style={{ fontSize: '24px', fontWeight: 700, color: '#0f172a', marginBottom: '8px' }}>840ms</span>
                    <div className="metric-trend trend-down" style={{ display: 'flex', alignItems: 'center', gap: '4px', fontSize: '12px', fontWeight: 600, color: '#dc2626' }}>
                        <span>↑ 45ms</span>
                        <span style={{ color: '#94a3b8', fontWeight: 500 }}>slower</span>
                    </div>
                </div>
                <div className="metric-tile" style={{ background: 'white', border: '1px solid #e2e8f0', borderRadius: '12px', padding: '20px', display: 'flex', flexDirection: 'column' }}>
                    <span className="metric-label" style={{ fontSize: '13px', color: '#64748b', fontWeight: 500, marginBottom: '8px' }}>Guardrail Block Rate</span>
                    <span className="metric-val" style={{ fontSize: '24px', fontWeight: 700, color: '#0f172a', marginBottom: '8px' }}>4.5%</span>
                    <div className="metric-trend" style={{ display: 'flex', alignItems: 'center', gap: '4px', fontSize: '12px', fontWeight: 600 }}>
                        <span style={{ color: '#94a3b8' }}>Stable</span>
                    </div>
                </div>
            </div>

            <div className="evals-grid" style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '24px', marginBottom: '24px' }}>
                <div className="chart-card" style={{ background: 'white', border: '1px solid #e2e8f0', borderRadius: '12px', padding: '24px', height: '320px', display: 'flex', flexDirection: 'column' }}>
                    <div className="chart-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
                        <div className="chart-title" style={{ fontSize: '16px', fontWeight: 600, color: '#1e293b' }}>Accuracy Trend</div>
                        <div className="chart-period" style={{ fontSize: '12px', color: '#64748b', background: '#f1f5f9', padding: '4px 8px', borderRadius: '6px', fontWeight: 500 }}>Last 30 Days</div>
                    </div>
                    <div className="chart-placeholder" style={{ flex: 1, background: '#f8fafc', borderRadius: '8px', border: '1px dashed #cbd5e1', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#94a3b8', fontSize: '13px' }}>
                        [Line Chart: Showing steady increase from 88% to 94%]
                    </div>
                </div>
                <div className="chart-card" style={{ background: 'white', border: '1px solid #e2e8f0', borderRadius: '12px', padding: '24px', height: '320px', display: 'flex', flexDirection: 'column' }}>
                    <div className="chart-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
                        <div className="chart-title" style={{ fontSize: '16px', fontWeight: 600, color: '#1e293b' }}>Error Distribution</div>
                        <div className="chart-period" style={{ fontSize: '12px', color: '#64748b', background: '#f1f5f9', padding: '4px 8px', borderRadius: '6px', fontWeight: 500 }}>Latest Run</div>
                    </div>
                    <div className="chart-placeholder" style={{ flex: 1, background: '#f8fafc', borderRadius: '8px', border: '1px dashed #cbd5e1', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#94a3b8', fontSize: '13px' }}>
                        [Bar Chart: Context Miss (40%), Hallucination (30%), Format (30%)]
                    </div>
                </div>
            </div>

            <div className="eval-table-card" style={{ background: 'white', border: '1px solid #e2e8f0', borderRadius: '12px', overflow: 'hidden' }}>
                <div className="table-header" style={{ padding: '20px 24px', borderBottom: '1px solid #f1f5f9', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <h3 style={{ fontSize: '16px', fontWeight: 600, color: '#1e293b', margin: 0 }}>Recent Evaluation Runs</h3>
                    <a href="#" style={{ color: '#059669', fontSize: '13px', fontWeight: 600, textDecoration: 'none' }}>View All</a>
                </div>
                <table className="eval-table" style={{ width: '100%', borderCollapse: 'collapse' }}>
                    <thead>
                        <tr>
                            <th style={{ textAlign: 'left', padding: '12px 24px', background: '#f8fafc', color: '#64748b', fontSize: '12px', fontWeight: 600, textTransform: 'uppercase' }}>Run ID</th>
                            <th style={{ textAlign: 'left', padding: '12px 24px', background: '#f8fafc', color: '#64748b', fontSize: '12px', fontWeight: 600, textTransform: 'uppercase' }}>Date</th>
                            <th style={{ textAlign: 'left', padding: '12px 24px', background: '#f8fafc', color: '#64748b', fontSize: '12px', fontWeight: 600, textTransform: 'uppercase' }}>Type</th>
                            <th style={{ textAlign: 'left', padding: '12px 24px', background: '#f8fafc', color: '#64748b', fontSize: '12px', fontWeight: 600, textTransform: 'uppercase' }}>Dataset</th>
                            <th style={{ textAlign: 'left', padding: '12px 24px', background: '#f8fafc', color: '#64748b', fontSize: '12px', fontWeight: 600, textTransform: 'uppercase' }}>Score</th>
                            <th style={{ textAlign: 'left', padding: '12px 24px', background: '#f8fafc', color: '#64748b', fontSize: '12px', fontWeight: 600, textTransform: 'uppercase' }}>Status</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr style={{ borderBottom: '1px solid #f1f5f9' }}>
                            <td style={{ fontFamily: 'monospace', padding: '16px 24px', color: '#334155', fontSize: '14px' }}>run-482</td>
                            <td style={{ padding: '16px 24px', color: '#334155', fontSize: '14px' }}>Today, 10:30 AM</td>
                            <td style={{ padding: '16px 24px', color: '#334155', fontSize: '14px' }}>Full Regression</td>
                            <td style={{ padding: '16px 24px', color: '#334155', fontSize: '14px' }}>v2.4_gold_set</td>
                            <td style={{ padding: '16px 24px', color: '#334155', fontSize: '14px' }}><span className="score-badge score-pass" style={{ fontWeight: 600, padding: '4px 8px', borderRadius: '4px', fontSize: '13px', background: '#dcfce7', color: '#166534' }}>94.2%</span></td>
                            <td style={{ padding: '16px 24px', color: '#334155', fontSize: '14px' }}>Completed</td>
                        </tr>
                        <tr style={{ borderBottom: '1px solid #f1f5f9' }}>
                            <td style={{ fontFamily: 'monospace', padding: '16px 24px', color: '#334155', fontSize: '14px' }}>run-481</td>
                            <td style={{ padding: '16px 24px', color: '#334155', fontSize: '14px' }}>Yesterday, 4:15 PM</td>
                            <td style={{ padding: '16px 24px', color: '#334155', fontSize: '14px' }}>Smoke Test</td>
                            <td style={{ padding: '16px 24px', color: '#334155', fontSize: '14px' }}>smoke_v1</td>
                            <td style={{ padding: '16px 24px', color: '#334155', fontSize: '14px' }}><span className="score-badge score-pass" style={{ fontWeight: 600, padding: '4px 8px', borderRadius: '4px', fontSize: '13px', background: '#dcfce7', color: '#166534' }}>100%</span></td>
                            <td style={{ padding: '16px 24px', color: '#334155', fontSize: '14px' }}>Completed</td>
                        </tr>
                        <tr style={{ borderBottom: '1px solid #f1f5f9' }}>
                            <td style={{ fontFamily: 'monospace', padding: '16px 24px', color: '#334155', fontSize: '14px' }}>run-480</td>
                            <td style={{ padding: '16px 24px', color: '#334155', fontSize: '14px' }}>Dec 12, 11:00 AM</td>
                            <td style={{ padding: '16px 24px', color: '#334155', fontSize: '14px' }}>Safety Check</td>
                            <td style={{ padding: '16px 24px', color: '#334155', fontSize: '14px' }}>adversarial_v3</td>
                            <td style={{ padding: '16px 24px', color: '#334155', fontSize: '14px' }}><span className="score-badge score-fail" style={{ fontWeight: 600, padding: '4px 8px', borderRadius: '4px', fontSize: '13px', background: '#fee2e2', color: '#991b1b' }}>88.5%</span></td>
                            <td style={{ padding: '16px 24px', color: '#334155', fontSize: '14px' }}>Failed (Threshold 90%)</td>
                        </tr>
                        <tr>
                            <td style={{ fontFamily: 'monospace', padding: '16px 24px', color: '#334155', fontSize: '14px' }}>run-479</td>
                            <td style={{ padding: '16px 24px', color: '#334155', fontSize: '14px' }}>Dec 11, 2:30 PM</td>
                            <td style={{ padding: '16px 24px', color: '#334155', fontSize: '14px' }}>Performance</td>
                            <td style={{ padding: '16px 24px', color: '#334155', fontSize: '14px' }}>load_test_1k</td>
                            <td style={{ padding: '16px 24px', color: '#334155', fontSize: '14px' }}><span className="score-badge score-warn" style={{ fontWeight: 600, padding: '4px 8px', borderRadius: '4px', fontSize: '13px', background: '#fef3c7', color: '#b45309' }}>91.0%</span></td>
                            <td style={{ padding: '16px 24px', color: '#334155', fontSize: '14px' }}>Warning (Latency)</td>
                        </tr>
                    </tbody>
                </table>
            </div>
        </>
    );
}
