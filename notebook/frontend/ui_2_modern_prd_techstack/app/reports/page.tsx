"use client";

import { useState, useMemo } from 'react';
import { useReports } from '@/hooks/useReports';
import { useProjectData } from '@/hooks/useProjectData';
import { Report, ReportType } from '@/types';
import NewReportModal from '@/components/Reports/NewReportModal';
import ReportDetailModal from '@/components/Reports/ReportDetailModal';

function formatDate(dateStr: string): string {
  const date = new Date(dateStr);
  return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
}

function getReportIcon(type: Report['type']): string {
  const icons: Record<string, string> = {
    'mvr': '📄',
    'slides': '📊',
    'dcr': '🔍',
    'validation_summary': '📝',
    'incident': '⚠️',
    'performance_audit': '📈'
  };
  return icons[type] || '📄';
}

function getReportTypeLabel(type: Report['type']): string {
  const labels: Record<string, string> = {
    'mvr': 'MVR',
    'slides': 'Slides',
    'dcr': 'DCR Analysis',
    'validation_summary': 'Validation Summary',
    'incident': 'Incident Report',
    'performance_audit': 'Performance Audit'
  };
  return labels[type] || type;
}

export default function Reports() {
    const { reports, loading } = useReports();
    const { project } = useProjectData();
    const [isNewReportModalOpen, setIsNewReportModalOpen] = useState(false);
    const [selectedReport, setSelectedReport] = useState<Report | null>(null);
    const [typeFilter, setTypeFilter] = useState<ReportType | 'all'>('all');
    const [periodFilter, setPeriodFilter] = useState<'all' | 'week' | 'month' | 'quarter'>('all');

    const projectName = project?.project_metadata?.name || "ChatEval Validation Project";

    // Filter reports
    const filteredReports = useMemo(() => {
        let filtered = reports || [];
        
        // Filter by type
        if (typeFilter !== 'all') {
            filtered = filtered.filter(r => r.type === typeFilter);
        }
        
        // Filter by period
        if (periodFilter !== 'all') {
            const now = new Date();
            const cutoffDate = new Date();
            
            if (periodFilter === 'week') {
                cutoffDate.setDate(now.getDate() - 7);
            } else if (periodFilter === 'month') {
                cutoffDate.setMonth(now.getMonth() - 1);
            } else if (periodFilter === 'quarter') {
                cutoffDate.setMonth(now.getMonth() - 3);
            }
            
            filtered = filtered.filter(r => {
                const reportDate = new Date(r.created_at);
                return reportDate >= cutoffDate;
            });
        }
        
        return filtered;
    }, [reports, typeFilter, periodFilter]);

    const handleNewReport = (reportData: { name: string; type: ReportType; description: string }) => {
        // In a real app, this would call an API to create the report
        console.log('Creating new report:', reportData);
        alert(`Report "${reportData.name}" creation initiated. In a full implementation, this would create the report file.`);
    };

    const handleReportClick = (report: Report) => {
        setSelectedReport(report);
    };

    const handleDownload = (e: React.MouseEvent, report: Report) => {
        e.stopPropagation();
        window.open(`/api/reports/${encodeURIComponent(report.id)}`, '_blank');
    };

    if (loading) {
        return (
            <div style={{ padding: '40px', textAlign: 'center' }}>
                <div>Loading reports...</div>
            </div>
        );
    }

    return (
        <>
            <div className="page-header">
                <div className="header-content">
                    <div className="breadcrumb">
                        <span>Projects</span>
                        <span className="separator">/</span>
                        <span className="current">{projectName}</span>
                    </div>
                    <h1 className="page-title">Report Studio</h1>
                    <p className="page-subtitle">Generate, review, and archive validation reports</p>
                </div>
            </div>

            <div className="report-layout" style={{ display: 'grid', gridTemplateColumns: '280px 1fr', gap: '30px', alignItems: 'start' }}>
                {/* Sidebar */}
                <aside>
                    <button 
                        className="new-report-btn" 
                        onClick={() => setIsNewReportModalOpen(true)}
                        style={{ background: '#059669', color: 'white', border: 'none', padding: '12px 24px', borderRadius: '8px', fontWeight: 600, cursor: 'pointer', width: '100%', marginBottom: '24px', transition: 'background 0.2s', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '8px' }}
                        onMouseEnter={(e) => e.currentTarget.style.background = '#047857'}
                        onMouseLeave={(e) => e.currentTarget.style.background = '#059669'}
                    >
                        <span>+</span> New Report
                    </button>

                    <div className="filter-panel" style={{ background: 'white', padding: '24px', borderRadius: '12px', border: '1px solid #e2e8f0' }}>
                        <div className="filter-group" style={{ marginBottom: '24px' }}>
                            <div className="filter-title" style={{ fontSize: '13px', textTransform: 'uppercase', letterSpacing: '0.5px', color: '#94a3b8', fontWeight: 700, marginBottom: '12px' }}>Type</div>
                            <div 
                                className={`filter-option ${typeFilter === 'all' ? 'active' : ''}`}
                                onClick={() => setTypeFilter('all')}
                                style={{ display: 'flex', alignItems: 'center', gap: '10px', padding: '8px 0', fontSize: '14px', cursor: 'pointer', transition: 'color 0.2s', color: typeFilter === 'all' ? '#059669' : '#64748b', fontWeight: typeFilter === 'all' ? 600 : 400 }}
                            >
                                All Reports
                            </div>
                            <div 
                                className={`filter-option ${typeFilter === 'validation_summary' ? 'active' : ''}`}
                                onClick={() => setTypeFilter('validation_summary')}
                                style={{ display: 'flex', alignItems: 'center', gap: '10px', padding: '8px 0', fontSize: '14px', cursor: 'pointer', transition: 'color 0.2s', color: typeFilter === 'validation_summary' ? '#059669' : '#64748b', fontWeight: typeFilter === 'validation_summary' ? 600 : 400 }}
                            >
                                Validation Summaries
                            </div>
                            <div 
                                className={`filter-option ${typeFilter === 'incident' ? 'active' : ''}`}
                                onClick={() => setTypeFilter('incident')}
                                style={{ display: 'flex', alignItems: 'center', gap: '10px', padding: '8px 0', fontSize: '14px', cursor: 'pointer', transition: 'color 0.2s', color: typeFilter === 'incident' ? '#059669' : '#64748b', fontWeight: typeFilter === 'incident' ? 600 : 400 }}
                            >
                                Incident Reports
                            </div>
                            <div 
                                className={`filter-option ${typeFilter === 'performance_audit' ? 'active' : ''}`}
                                onClick={() => setTypeFilter('performance_audit')}
                                style={{ display: 'flex', alignItems: 'center', gap: '10px', padding: '8px 0', fontSize: '14px', cursor: 'pointer', transition: 'color 0.2s', color: typeFilter === 'performance_audit' ? '#059669' : '#64748b', fontWeight: typeFilter === 'performance_audit' ? 600 : 400 }}
                            >
                                Performance Audits
                            </div>
                        </div>

                        <div className="filter-group" style={{ marginBottom: '0' }}>
                            <div className="filter-title" style={{ fontSize: '13px', textTransform: 'uppercase', letterSpacing: '0.5px', color: '#94a3b8', fontWeight: 700, marginBottom: '12px' }}>Period</div>
                            <div 
                                className={`filter-option ${periodFilter === 'all' ? 'active' : ''}`}
                                onClick={() => setPeriodFilter('all')}
                                style={{ display: 'flex', alignItems: 'center', gap: '10px', padding: '8px 0', fontSize: '14px', cursor: 'pointer', transition: 'color 0.2s', color: periodFilter === 'all' ? '#059669' : '#64748b', fontWeight: periodFilter === 'all' ? 600 : 400 }}
                            >
                                All Time
                            </div>
                            <div 
                                className={`filter-option ${periodFilter === 'week' ? 'active' : ''}`}
                                onClick={() => setPeriodFilter('week')}
                                style={{ display: 'flex', alignItems: 'center', gap: '10px', padding: '8px 0', fontSize: '14px', cursor: 'pointer', transition: 'color 0.2s', color: periodFilter === 'week' ? '#059669' : '#64748b', fontWeight: periodFilter === 'week' ? 600 : 400 }}
                            >
                                This Week
                            </div>
                            <div 
                                className={`filter-option ${periodFilter === 'month' ? 'active' : ''}`}
                                onClick={() => setPeriodFilter('month')}
                                style={{ display: 'flex', alignItems: 'center', gap: '10px', padding: '8px 0', fontSize: '14px', cursor: 'pointer', transition: 'color 0.2s', color: periodFilter === 'month' ? '#059669' : '#64748b', fontWeight: periodFilter === 'month' ? 600 : 400 }}
                            >
                                Last Month
                            </div>
                            <div 
                                className={`filter-option ${periodFilter === 'quarter' ? 'active' : ''}`}
                                onClick={() => setPeriodFilter('quarter')}
                                style={{ display: 'flex', alignItems: 'center', gap: '10px', padding: '8px 0', fontSize: '14px', cursor: 'pointer', transition: 'color 0.2s', color: periodFilter === 'quarter' ? '#059669' : '#64748b', fontWeight: periodFilter === 'quarter' ? 600 : 400 }}
                            >
                                Last Quarter
                            </div>
                        </div>
                    </div>
                </aside>

                {/* Grid */}
                <div className="report-grid" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))', gap: '24px' }}>
                    {filteredReports && filteredReports.length > 0 ? (
                        filteredReports.map((report) => {
                            const iconBg = report.type === 'mvr' ? '#fee2e2' : 
                                          report.type === 'slides' ? '#dbeafe' : 
                                          report.type === 'dcr' ? '#f0fdf4' : '#f1f5f9';
                            const iconColor = report.type === 'mvr' ? '#dc2626' : 
                                            report.type === 'slides' ? '#2563eb' : 
                                            report.type === 'dcr' ? '#059669' : '#64748b';

                            return (
                                <div 
                                    key={report.id} 
                                    className="report-card" 
                                    onClick={() => handleReportClick(report)}
                                    style={{ 
                                        background: 'white', 
                                        border: '1px solid #e2e8f0', 
                                        borderRadius: '12px', 
                                        padding: '20px', 
                                        transition: 'all 0.2s', 
                                        position: 'relative',
                                        cursor: 'pointer'
                                    }}
                                    onMouseEnter={(e) => {
                                        e.currentTarget.style.borderColor = '#059669';
                                        e.currentTarget.style.boxShadow = '0 4px 6px -1px rgba(0, 0, 0, 0.1)';
                                    }}
                                    onMouseLeave={(e) => {
                                        e.currentTarget.style.borderColor = '#e2e8f0';
                                        e.currentTarget.style.boxShadow = 'none';
                                    }}
                                >
                                    <div 
                                        className="report-icon" 
                                        style={{ 
                                            width: '40px', 
                                            height: '40px', 
                                            background: iconBg, 
                                            color: iconColor, 
                                            borderRadius: '8px', 
                                            display: 'flex', 
                                            alignItems: 'center', 
                                            justifyContent: 'center', 
                                            fontSize: '20px', 
                                            marginBottom: '16px' }}
                                    >
                                        {getReportIcon(report.type)}
                                    </div>
                                    <div className="report-title" style={{ fontWeight: 600, color: '#334155', marginBottom: '6px', fontSize: '16px' }}>
                                        {report.name}
                                    </div>
                                    <div className="report-meta" style={{ color: '#94a3b8', fontSize: '13px', marginBottom: '16px' }}>
                                        {formatDate(report.created_at)} • {getReportTypeLabel(report.type)}
                                    </div>
                                    <div className="report-footer" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', paddingTop: '16px', borderTop: '1px solid #f1f5f9' }}>
                                        <span 
                                            className={`status-badge ${report.status}`}
                                            style={{ 
                                                fontSize: '12px', 
                                                padding: '4px 8px', 
                                                borderRadius: '4px', 
                                                fontWeight: 500, 
                                                background: report.status === 'finalized' ? '#dcfce7' : '#f1f5f9', 
                                                color: report.status === 'finalized' ? '#166534' : '#64748b' 
                                            }}
                                        >
                                            {report.status === 'finalized' ? 'Finalized' : 'Draft'}
                                        </span>
                                        <button
                                            onClick={(e) => handleDownload(e, report)}
                                            className="action-link" 
                                            style={{ 
                                                color: '#059669', 
                                                fontSize: '13px', 
                                                fontWeight: 600, 
                                                textDecoration: 'none',
                                                background: 'none',
                                                border: 'none',
                                                cursor: 'pointer',
                                                padding: 0
                                            }}
                                        >
                                            {report.type === 'slides' ? 'View' : 'Download'}
                                        </button>
                                    </div>
                                </div>
                            );
                        })
                    ) : (
                        <div style={{ gridColumn: '1 / -1', padding: '40px', textAlign: 'center', color: '#64748b' }}>
                            {reports && reports.length > 0 
                                ? 'No reports match the selected filters' 
                                : 'No reports available'}
                        </div>
                    )}
                </div>
            </div>

            {/* Modals */}
            <NewReportModal
                isOpen={isNewReportModalOpen}
                onClose={() => setIsNewReportModalOpen(false)}
                onSubmit={handleNewReport}
            />
            <ReportDetailModal
                isOpen={selectedReport !== null}
                report={selectedReport}
                onClose={() => setSelectedReport(null)}
            />
        </>
    );
}
