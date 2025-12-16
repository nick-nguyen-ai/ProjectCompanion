export interface ActivityItem {
  id: string;
  type: "eval" | "report" | "decision" | "task" | "issue" | "sync";
  title: string;
  description: string;
  timestamp: string;
  author?: string;
  metadata?: Record<string, any>;
}

export interface SyncOperation {
  sync_id: string;
  timestamp: string;
  initiated_by: string;
  sync_type: string;
  description: string;
  tasks_synced: number;
  issues_synced: number;
  status: string;
  metrics?: {
    overall_completion?: string;
    average_pass_rate?: string;
  };
}

