"use client";

import { useState, useEffect } from 'react';
import { useCoAgent } from '@copilotkit/react-core';
import { CopilotSidebar } from '@copilotkit/react-ui';
import { useTasks } from '@/hooks/useTasks';
import { useProjectData } from '@/hooks/useProjectData';
import { Task } from '@/types';
import { AgentState } from '@/types/agent';

function formatDate(dateStr?: string): string {
  if (!dateStr) return '';
  const date = new Date(dateStr);
  return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
}

function getInitials(name: string): string {
  return name.split(' ').map(n => n[0]).join('').toUpperCase().substring(0, 2);
}

function getCategoryColor(category: string): string {
  const colors: Record<string, string> = {
    'Planning': '#f3f4f6',
    'Management': '#dbeafe',
    'Analysis': '#e0e7ff',
    'Testing': '#fce7f3',
    'Reporting': '#fef3c7',
    'Communication': '#d1fae5'
  };
  return colors[category] || '#f3f4f6';
}

function getCategoryTextColor(category: string): string {
  const colors: Record<string, string> = {
    'Planning': '#374151',
    'Management': '#1e40af',
    'Analysis': '#4338ca',
    'Testing': '#be185d',
    'Reporting': '#b45309',
    'Communication': '#065f46'
  };
  return colors[category] || '#374151';
}

export default function Tasks() {
    const { tasks: apiTasks, stats: apiStats, loading: apiLoading } = useTasks();
    const { project } = useProjectData();
    const [initialTasksLoaded, setInitialTasksLoaded] = useState(false);

    const projectName = project?.project_metadata?.name || "ChatEval Validation Project";
    const teamMembers = project?.team_members || [];

    // Initialize agent state with data from API
    const { state, setState } = useCoAgent<AgentState>({
        name: "taskAgent",
        initialState: {
            tasks: [],
            team_members: teamMembers,
            project_name: projectName,
            project_description: project?.project_metadata?.description,
        },
    });

    // Load initial tasks from API into agent state
    useEffect(() => {
        if (!apiLoading && apiTasks.length > 0 && !initialTasksLoaded) {
            // Convert API tasks to agent state format
            const agentTasks = apiTasks.map(task => ({
                Task_ID: task.Task_ID,
                Task_Name: task.Task_Name,
                Owner: task.Owner,
                Role: task.Role,
                Category: task.Category,
                Priority: task.Priority,
                Status: task.Status,
                Start_Date: task.Start_Date,
                Target_Date: task.Target_Date,
                Completed_Date: task.Completed_Date,
                Progress_Percent: task.Progress_Percent,
                Estimated_Hours: task.Estimated_Hours,
                Actual_Hours: task.Actual_Hours,
                Dependencies: task.Dependencies,
                Notes: task.Notes,
            }));

            setState({
                tasks: agentTasks,
                team_members: teamMembers,
                project_name: projectName,
                project_description: project?.project_metadata?.description,
            });
            setInitialTasksLoaded(true);
        }
    }, [apiTasks, apiLoading, teamMembers, projectName, project, setState, initialTasksLoaded]);

    // Use tasks from agent state if available, otherwise fall back to API
    const tasks = state?.tasks && state.tasks.length > 0 ? state.tasks : apiTasks;
    const stats = apiStats;

    if (apiLoading && !initialTasksLoaded) {
        return (
            <div style={{ padding: '40px', textAlign: 'center' }}>
                <div>Loading tasks...</div>
            </div>
        );
    }

    const pendingTasks = tasks.filter(t => t.Status === 'pending' || (!t.Status && t.Progress_Percent === 0));
    const inProgressTasks = tasks.filter(t => t.Status === 'in_progress');
    const completedTasks = tasks.filter(t => t.Status === 'completed');

    return (
        <CopilotSidebar
            defaultOpen={false}
            labels={{
                title: "AI Task Assistant",
                initial: "👋 Hi! I'm your AI task assistant for the ChatEval Validation Project. I can help you:\n\n- **Create tasks** - \"Create a task 'Review code' assigned to Emily\"\n- **Update status** - \"Move task T010 to in-progress\"\n- **Assign tasks** - \"Assign task T015 to Nick\"\n- **Analyze conversations** - Paste a conversation and I'll extract task assignments\n\nTry asking me to create or update a task!"
            }}
        >
            <div className="page-header">
                <div className="header-content">
                    <div className="breadcrumb">
                        <span>Projects</span>
                        <span className="separator">/</span>
                        <span className="current">{projectName}</span>
                    </div>
                    <h1 className="page-title">Tasks & Delivery</h1>
                    <p className="page-subtitle">Track validation tasks and project deliverables</p>
                </div>
                <div className="header-actions">
                    <div style={{ fontSize: '14px', color: '#64748b', padding: '8px 16px' }}>
                        Total: {stats?.total || 0} | Completed: {stats?.completed || 0} ({stats?.completion_percentage || 0}%)
                    </div>
                </div>
            </div>

            <div className="kanban-board" style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '24px', alignItems: 'start', height: 'calc(100vh - 250px)', overflowX: 'auto' }}>
                {/* Column 1: To Do */}
                <div className="kanban-column" style={{ background: '#f8fafc', borderRadius: '12px', padding: '16px', height: '100%', display: 'flex', flexDirection: 'column' }}>
                    <div className="column-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px', padding: '0 4px' }}>
                        <span className="column-title" style={{ fontSize: '14px', fontWeight: 700, color: '#475569', textTransform: 'uppercase' }}>To Do</span>
                        <span className="task-count" style={{ background: '#e2e8f0', color: '#64748b', fontSize: '12px', padding: '2px 8px', borderRadius: '12px', fontWeight: 600 }}>{pendingTasks.length}</span>
                    </div>
                    <div className="task-list" style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '12px' }}>
                        {pendingTasks.map((task) => (
                            <div key={task.Task_ID} className="task-card" style={{ background: 'white', border: '1px solid #e2e8f0', borderRadius: '8px', padding: '16px', boxShadow: '0 1px 2px rgba(0, 0, 0, 0.05)', cursor: 'pointer', transition: 'all 0.2s' }}>
                                <div className="task-tags" style={{ display: 'flex', gap: '6px', marginBottom: '8px' }}>
                                    <span 
                                        className="task-tag" 
                                        style={{ 
                                            fontSize: '11px', 
                                            padding: '2px 6px', 
                                            borderRadius: '4px', 
                                            fontWeight: 600, 
                                            background: getCategoryColor(task.Category), 
                                            color: getCategoryTextColor(task.Category) 
                                        }}
                                    >
                                        {task.Category}
                                    </span>
                                </div>
                                <div className="task-body" style={{ fontSize: '14px', color: '#1e293b', fontWeight: 500, marginBottom: '12px', lineHeight: 1.4 }}>
                                    {task.Task_Name}
                                </div>
                                <div className="task-footer" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                    <div className="task-assignee" style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                                        <div 
                                            className="assignee-avatar" 
                                            style={{ 
                                                width: '24px', 
                                                height: '24px', 
                                                borderRadius: '50%', 
                                                background: '#cbd5e1', 
                                                fontSize: '10px', 
                                                display: 'flex', 
                                                alignItems: 'center', 
                                                justifyContent: 'center', 
                                                color: 'white', 
                                                fontWeight: 600 
                                            }}
                                        >
                                            {getInitials(task.Owner)}
                                        </div>
                                        <span style={{ fontSize: '12px', color: '#64748b' }}>{task.Owner}</span>
                                    </div>
                                    <span className="task-due" style={{ fontSize: '12px', color: '#94a3b8' }}>
                                        {task.Target_Date ? formatDate(task.Target_Date) : 'No date'}
                                    </span>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>

                {/* Column 2: In Progress */}
                <div className="kanban-column" style={{ background: '#f8fafc', borderRadius: '12px', padding: '16px', height: '100%', display: 'flex', flexDirection: 'column' }}>
                    <div className="column-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px', padding: '0 4px' }}>
                        <span className="column-title" style={{ fontSize: '14px', fontWeight: 700, color: '#475569', textTransform: 'uppercase' }}>In Progress</span>
                        <span className="task-count" style={{ background: '#e2e8f0', color: '#64748b', fontSize: '12px', padding: '2px 8px', borderRadius: '12px', fontWeight: 600 }}>{inProgressTasks.length}</span>
                    </div>
                    <div className="task-list" style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '12px' }}>
                        {inProgressTasks.map((task) => (
                            <div key={task.Task_ID} className="task-card" style={{ background: 'white', border: '1px solid #e2e8f0', borderRadius: '8px', padding: '16px', boxShadow: '0 1px 2px rgba(0, 0, 0, 0.05)', cursor: 'pointer', transition: 'all 0.2s' }}>
                                <div className="task-tags" style={{ display: 'flex', gap: '6px', marginBottom: '8px' }}>
                                    <span 
                                        className="task-tag" 
                                        style={{ 
                                            fontSize: '11px', 
                                            padding: '2px 6px', 
                                            borderRadius: '4px', 
                                            fontWeight: 600, 
                                            background: getCategoryColor(task.Category), 
                                            color: getCategoryTextColor(task.Category) 
                                        }}
                                    >
                                        {task.Category}
                                    </span>
                                </div>
                                <div className="task-body" style={{ fontSize: '14px', color: '#1e293b', fontWeight: 500, marginBottom: '12px', lineHeight: 1.4 }}>
                                    {task.Task_Name}
                                </div>
                                <div style={{ marginBottom: '8px' }}>
                                    <div style={{ fontSize: '12px', color: '#64748b', marginBottom: '4px' }}>Progress: {task.Progress_Percent}%</div>
                                    <div style={{ height: '4px', background: '#f1f5f9', borderRadius: '2px', overflow: 'hidden' }}>
                                        <div style={{ height: '100%', background: '#059669', width: `${task.Progress_Percent}%` }}></div>
                                    </div>
                                </div>
                                <div className="task-footer" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                    <div className="task-assignee" style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                                        <div 
                                            className="assignee-avatar" 
                                            style={{ 
                                                width: '24px', 
                                                height: '24px', 
                                                borderRadius: '50%', 
                                                background: '#cbd5e1', 
                                                fontSize: '10px', 
                                                display: 'flex', 
                                                alignItems: 'center', 
                                                justifyContent: 'center', 
                                                color: 'white', 
                                                fontWeight: 600 
                                            }}
                                        >
                                            {getInitials(task.Owner)}
                                        </div>
                                        <span style={{ fontSize: '12px', color: '#64748b' }}>{task.Owner}</span>
                                    </div>
                                    <span className="task-due" style={{ fontSize: '12px', color: '#94a3b8' }}>
                                        {task.Target_Date ? formatDate(task.Target_Date) : 'No date'}
                                    </span>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>

                {/* Column 3: Done */}
                <div className="kanban-column" style={{ background: '#f8fafc', borderRadius: '12px', padding: '16px', height: '100%', display: 'flex', flexDirection: 'column' }}>
                    <div className="column-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px', padding: '0 4px' }}>
                        <span className="column-title" style={{ fontSize: '14px', fontWeight: 700, color: '#475569', textTransform: 'uppercase' }}>Done</span>
                        <span className="task-count" style={{ background: '#e2e8f0', color: '#64748b', fontSize: '12px', padding: '2px 8px', borderRadius: '12px', fontWeight: 600 }}>{completedTasks.length}</span>
                    </div>
                    <div className="task-list" style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '12px' }}>
                        {completedTasks.map((task) => (
                            <div key={task.Task_ID} className="task-card" style={{ background: 'white', border: '1px solid #e2e8f0', borderRadius: '8px', padding: '16px', boxShadow: '0 1px 2px rgba(0, 0, 0, 0.05)', cursor: 'pointer', transition: 'all 0.2s', opacity: 0.8 }}>
                                <div className="task-tags" style={{ display: 'flex', gap: '6px', marginBottom: '8px' }}>
                                    <span 
                                        className="task-tag" 
                                        style={{ 
                                            fontSize: '11px', 
                                            padding: '2px 6px', 
                                            borderRadius: '4px', 
                                            fontWeight: 600, 
                                            background: getCategoryColor(task.Category), 
                                            color: getCategoryTextColor(task.Category) 
                                        }}
                                    >
                                        {task.Category}
                                    </span>
                                </div>
                                <div className="task-body" style={{ fontSize: '14px', color: '#1e293b', fontWeight: 500, marginBottom: '12px', lineHeight: 1.4 }}>
                                    {task.Task_Name}
                                </div>
                                <div className="task-footer" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                    <div className="task-assignee" style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                                        <div 
                                            className="assignee-avatar" 
                                            style={{ 
                                                width: '24px', 
                                                height: '24px', 
                                                borderRadius: '50%', 
                                                background: '#cbd5e1', 
                                                fontSize: '10px', 
                                                display: 'flex', 
                                                alignItems: 'center', 
                                                justifyContent: 'center', 
                                                color: 'white', 
                                                fontWeight: 600 
                                            }}
                                        >
                                            {getInitials(task.Owner)}
                                        </div>
                                        <span style={{ fontSize: '12px', color: '#64748b' }}>{task.Owner}</span>
                                    </div>
                                    <span className="task-due" style={{ fontSize: '12px', color: '#94a3b8' }}>
                                        {task.Completed_Date ? formatDate(task.Completed_Date) : 'Done'}
                                    </span>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>
            </div>
        </CopilotSidebar>
    );
}
