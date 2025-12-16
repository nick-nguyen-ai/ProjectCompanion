export type IssueStatus = "Open" | "Closed" | "In Progress" | "Resolved";
export type IssueSeverity = "Low" | "Medium" | "High" | "Critical";
export type IssueCategory = "Performance" | "Safety" | "Documentation" | "Configuration" | "Integration" | "Bug";

export interface Issue {
  Issue_ID: string;
  Title: string;
  Category: IssueCategory;
  Severity: IssueSeverity;
  Priority: string;
  Status: IssueStatus;
  Owner: string;
  Reporter: string;
  Discovered_Date?: string;
  Target_Resolution_Date?: string;
  Resolved_Date?: string;
  Description: string;
  Impact?: string;
  Recommendation?: string;
  Related_Tasks?: string;
  Location?: string;
}

export interface IssueStats {
  total: number;
  open: number;
  closed: number;
  high_severity: number;
  by_category: Record<string, number>;
}

