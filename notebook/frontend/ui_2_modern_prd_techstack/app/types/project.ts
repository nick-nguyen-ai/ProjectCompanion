export interface ProjectMetadata {
  name: string;
  description: string;
  risk_tier: "Low" | "Medium" | "High";
  system_type: string;
  created_at: string;
  updated_at: string;
  validation_period: {
    start: string;
    end: string;
  };
  stakeholders: string[];
  design_doc_path?: string;
}

export interface TeamMember {
  name: string;
  role: "manager" | "validator" | "engineer";
  skills: string[];
  email: string;
  responsibilities: string;
}

export interface ValidationTest {
  id: string;
  name: string;
  category: string;
  owner: string;
  status: "pending" | "in_progress" | "completed";
  priority: string;
  target_date?: string;
  completed_date?: string;
  pass_rate?: number;
  notes?: string;
}

export interface PolicyGap {
  id: string;
  category: string;
  description: string;
  severity: "Low" | "Medium" | "High";
  status: string;
}

export interface Finding {
  id: string;
  category: string;
  description: string;
  severity: "Low" | "Medium" | "High";
  status: string;
  owner?: string;
}

export interface ProjectContext {
  ledger_version: string;
  project_metadata: ProjectMetadata;
  team_members: TeamMember[];
  validation_plan: {
    risk_tier: string;
    system_type: string;
    min_test_queries?: number;
    adversarial_testing_required?: boolean;
    approval_level?: string;
    timeline_weeks?: number;
    tests: ValidationTest[];
  };
  policy_gaps?: PolicyGap[];
  findings?: Finding[];
  validation_status?: {
    overall_status: string;
    completion_percentage?: number;
    mvr_status?: string;
    slides_status?: string;
  };
}

