export type ReportStatus = "draft" | "finalized" | "approved";
export type ReportType = "mvr" | "slides" | "dcr" | "validation_summary" | "incident" | "performance_audit";

export interface Report {
  id: string;
  name: string;
  type: ReportType;
  status: ReportStatus;
  created_at: string;
  updated_at?: string;
  author?: string;
  file_path: string;
  content?: string;
  metadata?: Record<string, any>;
}

