export type TaskStatus = "pending" | "in_progress" | "completed" | "blocked";
export type TaskPriority = "Low" | "Medium" | "High";
export type TaskCategory = "Planning" | "Management" | "Analysis" | "Testing" | "Reporting" | "Communication";

export interface Task {
  Task_ID: string;
  Task_Name: string;
  Owner: string;
  Role: string;
  Category: TaskCategory;
  Priority: TaskPriority;
  Status: TaskStatus;
  Start_Date?: string;
  Target_Date?: string;
  Completed_Date?: string;
  Progress_Percent: number;
  Estimated_Hours?: number;
  Actual_Hours?: number;
  Dependencies?: string;
  Notes?: string;
}

export interface TaskStats {
  total: number;
  completed: number;
  in_progress: number;
  pending: number;
  completion_percentage: number;
}

