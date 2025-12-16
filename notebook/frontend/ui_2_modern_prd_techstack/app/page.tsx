"use client";

import Link from "next/link";
import { useProjectData } from "@/hooks/useProjectData";
import { useTasks } from "@/hooks/useTasks";
import { useIssues } from "@/hooks/useIssues";
import { useActivity } from "@/hooks/useActivity";

function formatDate(dateStr: string): string {
  if (!dateStr) return '';
  const date = new Date(dateStr);
  return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
}

function calculateDaysUntil(targetDate: string): number {
  if (!targetDate) return 0;
  const target = new Date(targetDate);
  const today = new Date();
  const diff = target.getTime() - today.getTime();
  return Math.ceil(diff / (1000 * 60 * 60 * 24));
}

function calculateAveragePassRate(tasks: any[]): number {
  const testsWithPassRate = tasks.filter(t => t.pass_rate !== undefined && t.pass_rate !== null);
  if (testsWithPassRate.length === 0) return 0;
  const sum = testsWithPassRate.reduce((acc, t) => acc + (t.pass_rate || 0), 0);
  return Math.round((sum / testsWithPassRate.length) * 10) / 10;
}

export default function Home() {
  const { project, loading: projectLoading } = useProjectData();
  const { tasks, stats: taskStats, loading: tasksLoading } = useTasks();
  const { issues, stats: issueStats, loading: issuesLoading } = useIssues();
  const { activities, loading: activityLoading } = useActivity();

  const loading = projectLoading || tasksLoading || issuesLoading || activityLoading;

  if (loading) {
    return (
      <div style={{ padding: '40px', textAlign: 'center' }}>
        <div>Loading project data...</div>
      </div>
    );
  }

  const projectName = project?.project_metadata?.name || "ChatEval Validation Project";
  const projectDescription = project?.project_metadata?.description || "Comprehensive validation of multi-agent LLM evaluation system";
  const validationStatus = project?.validation_status?.overall_status || "Complete";
  const riskTier = project?.project_metadata?.risk_tier || "Medium";
  
  const validationCoverage = taskStats?.completion_percentage || 0;
  const openIssuesCount = issueStats?.open || 0;
  
  // Calculate average pass rate from validation tests
  const avgPassRate = project?.validation_plan?.tests 
    ? calculateAveragePassRate(project.validation_plan.tests)
    : 0;

  // Calculate days until end of validation period
  const endDate = project?.project_metadata?.validation_period?.end;
  const daysUntilEnd = endDate ? calculateDaysUntil(endDate) : 0;

  return (
    <>
      {/* Page Header */}
      <div className="page-header">
        <div className="header-content">
          <div className="breadcrumb">
            <span>Projects</span>
            <span className="separator">/</span>
            <span className="current">{projectName}</span>
          </div>
          <h1 className="page-title">Project Dashboard</h1>
          <p className="page-subtitle">{projectDescription}</p>
        </div>
        <div className="header-status">
          <div className="status-item">
            <span className="status-label">Status</span>
            <span className={`status-value ${validationStatus === 'Complete' ? 'green' : ''}`}>
              {validationStatus}
            </span>
          </div>
          <div className="status-item">
            <span className="status-label">Risk Tier</span>
            <span className="status-value">{riskTier}</span>
          </div>
          <div className="status-item">
            <span className="status-label">System Type</span>
            <span className="status-value">{project?.project_metadata?.system_type || 'Agentic'}</span>
          </div>
        </div>
      </div>

      {/* Stats Overview */}
      <div className="stats-container">
        <div className="stat-box">
          <div className="stat-icon green">✓</div>
          <div className="stat-info">
            <div className="stat-value">{validationCoverage}%</div>
            <div className="stat-label">Validation Coverage</div>
          </div>
        </div>
        <div className="stat-box">
          <div className="stat-icon blue">📊</div>
          <div className="stat-info">
            <div className="stat-value">{avgPassRate}%</div>
            <div className="stat-label">Avg Eval Pass Rate</div>
          </div>
        </div>
        <div className="stat-box">
          <div className="stat-icon amber">⚠</div>
          <div className="stat-info">
            <div className="stat-value">{openIssuesCount}</div>
            <div className="stat-label">Open Issues</div>
          </div>
        </div>
        <div className="stat-box">
          <div className="stat-icon purple">📅</div>
          <div className="stat-info">
            <div className="stat-value">
              {daysUntilEnd > 0 ? `${daysUntilEnd} days` : daysUntilEnd === 0 ? 'Today' : 'Complete'}
            </div>
            <div className="stat-label">
              {daysUntilEnd > 0 ? 'Until Validation End' : daysUntilEnd === 0 ? 'Validation Ends' : 'Validation Complete'}
            </div>
          </div>
        </div>
      </div>

      {/* Quick Actions Bar */}
      <div className="quick-actions">
        <button className="quick-action-btn primary">
          <span className="action-icon">📄</span>
          <span>Generate Report</span>
        </button>
        <Link href="/graph" className="quick-action-btn">
          <span className="action-icon">🔍</span>
          <span>View Agent Graph</span>
        </Link>
        <button className="quick-action-btn">
          <span className="action-icon">🎯</span>
          <span>Trace Query</span>
        </button>
        <button className="quick-action-btn">
          <span className="action-icon">✅</span>
          <span>Run Checks</span>
        </button>
      </div>

      {/* Content Grid */}
      <div className="content-grid">
        {/* Activity Feed */}
        <div className="content-section">
          <div className="section-header">
            <h2>Recent Activity</h2>
            <Link href="#" className="view-all">View All →</Link>
          </div>
          <div className="activity-feed">
            {activities && activities.length > 0 ? (
              activities.slice(0, 5).map((activity) => {
                const timeAgo = (() => {
                  const date = new Date(activity.timestamp);
                  const now = new Date();
                  const diffMs = now.getTime() - date.getTime();
                  const diffHours = Math.floor(diffMs / (1000 * 60 * 60));
                  const diffDays = Math.floor(diffHours / 24);
                  
                  if (diffHours < 1) return 'Just now';
                  if (diffHours < 24) return `${diffHours} hour${diffHours > 1 ? 's' : ''} ago`;
                  if (diffDays === 1) return 'Yesterday';
                  return `${diffDays} days ago`;
                })();

                const markerClass = activity.type === 'eval' ? 'eval' : 
                                  activity.type === 'report' ? 'report' :
                                  activity.type === 'task' ? 'task' : 'decision';

                return (
                  <div key={activity.id} className="feed-item">
                    <div className={`feed-marker ${markerClass}`}></div>
                    <div className="feed-content">
                      <div className="feed-title">{activity.title}</div>
                      <div className="feed-description">{activity.description}</div>
                      <div className="feed-time">{timeAgo}</div>
                    </div>
                  </div>
                );
              })
            ) : (
              <div style={{ padding: '20px', color: '#64748b' }}>No recent activity</div>
            )}
          </div>
        </div>

        {/* Issues Panel */}
        <div className="content-section">
          <div className="section-header">
            <h2>Active Issues</h2>
            <Link href="/issues" className="view-all">View All →</Link>
          </div>
          <div className="issues-list">
            {issues && issues.filter(i => i.Status === 'Open').length > 0 ? (
              issues
                .filter(i => i.Status === 'Open')
                .slice(0, 3)
                .map((issue) => {
                  const severityClass = issue.Severity.toLowerCase();
                  const dueDate = issue.Target_Resolution_Date 
                    ? formatDate(issue.Target_Resolution_Date)
                    : 'No due date';

                  return (
                    <div key={issue.Issue_ID} className={`issue-card ${severityClass}`}>
                      <div className="issue-header">
                        <span className={`issue-severity ${severityClass}`}>
                          {issue.Severity.toUpperCase()}
                        </span>
                        <span className="issue-id">#{issue.Issue_ID}</span>
                      </div>
                      <div className="issue-title">{issue.Title}</div>
                      <div className="issue-footer">
                        <span className="issue-owner">{issue.Owner}</span>
                        <span className="issue-due">Due {dueDate}</span>
                      </div>
                    </div>
                  );
                })
            ) : (
              <div style={{ padding: '20px', color: '#64748b' }}>No open issues</div>
            )}
          </div>
        </div>
      </div>

      {/* Bottom Section */}
      <div className="bottom-section">
        <div className="info-card">
          <h3>Validation Period</h3>
          <div className="milestone-info">
            {endDate && (
              <>
                <div className="milestone-date">{formatDate(endDate)}</div>
                <div className="milestone-name">Validation End Date</div>
                <div className="milestone-progress">
                  <div className="progress-track">
                    <div 
                      className="progress-bar" 
                      style={{ width: `${validationCoverage}%` }}
                    ></div>
                  </div>
                  <span className="progress-text">{validationCoverage}% Complete</span>
                </div>
              </>
            )}
            {!endDate && (
              <div style={{ color: '#64748b' }}>No end date set</div>
            )}
          </div>
        </div>
        <div className="info-card">
          <h3>Team Workload</h3>
          <div className="workload-info">
            {project?.team_members && project.team_members.length > 0 ? (
              project.team_members.map((member) => {
                const memberTasks = tasks.filter(t => t.Owner === member.name);
                const completedTasks = memberTasks.filter(t => t.Status === 'completed').length;
                const totalTasks = memberTasks.length;
                const workloadPercent = totalTasks > 0 
                  ? Math.round((completedTasks / totalTasks) * 100)
                  : 0;

                return (
                  <div key={member.name} className="workload-item">
                    <span className="member-name">{member.name}</span>
                    <div className="workload-bar">
                      <div 
                        className="workload-fill" 
                        style={{ width: `${workloadPercent}%` }}
                      ></div>
                    </div>
                    <span className="workload-count">{totalTasks} tasks</span>
                  </div>
                );
              })
            ) : (
              <div style={{ color: '#64748b', padding: '10px' }}>No team data available</div>
            )}
          </div>
        </div>
      </div>
    </>
  );
}
