import { Task } from './task';
import { TeamMember } from './project';

/**
 * Agent state interface matching backend NotebookAgentState
 * This state is shared between frontend and backend via CopilotKit
 */
export interface AgentState {
  tasks: Task[];
  team_members: TeamMember[];
  project_name: string;
  project_description?: string;
}

