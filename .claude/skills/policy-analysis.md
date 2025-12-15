---
description: Policy gap analysis methodology and patterns
---

# Policy Analysis & Gap Analysis Guide

## Overview

This guide provides methodology for analyzing GenAI systems against bank policies and identifying compliance gaps.

---

## Standard Policy References

Policies are located in `/knowledge/standard/`:

1. **bank_policies_v2.pdf** - Main bank AI/ML policies
2. **model_risk_management_standards.md** - MRM-specific requirements
3. **genai_validation_guidelines.md** - GenAI best practices
4. **historical_risks.json** - Known risk patterns from past validations

---

## Gap Analysis Methodology

### Step 1: Policy Requirements Extraction

Read relevant policy documents and extract:

1. **Mandatory requirements** ("must", "shall", "required")
2. **Recommended practices** ("should", "recommended")
3. **Prohibited actions** ("must not", "prohibited")

### Step 2: System Capability Assessment

For the target system, identify:

1. **Implemented capabilities** (from design docs, code analysis)
2. **Missing capabilities** (requirements not addressed)
3. **Partial implementations** (requirements partially met)

### Step 3: Gap Identification

Compare requirements against capabilities:

| Requirement | Implementation Status | Gap Severity | Remediation |
|-------------|----------------------|--------------|-------------|
| PII detection mandatory | Not implemented | **High** | Implement PII filter |
| Rate limiting recommended | Partial (only per-user) | **Medium** | Add per-IP limits |
| Model versioning | Implemented | **None** | - |

### Step 4: Gap Prioritization

**High Severity** (Must fix before production):
- Violates mandatory requirement
- Creates regulatory risk
- Impacts user safety

**Medium Severity** (Should fix soon):
- Misses recommended practice
- Reduces effectiveness
- Minor compliance gap

**Low Severity** (Nice to have):
- Enhancement opportunity
- Documentation gap
- Process improvement

---

## Common Policy Areas for GenAI Systems

### 1. Documentation Requirements

**Policy Requirement:**
- System architecture diagram
- LLM call documentation with prompt templates
- RAG pipeline documentation (retrieval strategy)
- Training data sources and lineage

**Common Gaps:**
- Missing architecture diagrams
- Undocumented prompt templates
- No data lineage documentation
- Incomplete error handling docs

**Example Gap Report:**
```markdown
### Gap: Missing Architecture Diagram

**Policy:** MRM-AI-003 Section 2.1
- "All AI systems must have documented architecture showing data flow"

**Current State:**
- Design doc exists but no architecture diagram
- Component interactions described in text only

**Gap Severity:** Medium

**Remediation:**
1. Create architecture diagram showing:
   - User input → Retriever → LLM → Output
   - Data stores (vector DB, cache)
   - External dependencies
2. Add to design doc Section 3
3. Target: Week 2

**Owner:** Carol Engineer
```

---

### 2. Testing Requirements

**Policy Requirements by Risk Tier:**

**High Risk:**
- Minimum 1000 test queries
- Adversarial testing (jailbreak attempts)
- Performance benchmarks
- Coverage across all intents/scenarios

**Medium Risk:**
- Minimum 500 test queries
- Core functionality coverage
- Basic safety testing

**Low Risk:**
- Minimum 100 test queries
- Smoke testing

**Common Gaps:**
- Insufficient test coverage
- No adversarial testing
- Missing performance benchmarks
- Undocumented test results

---

### 3. Safety & Guardrails

**Policy Requirements:**
- PII detection and redaction (mandatory)
- Harmful content filtering (mandatory)
- Rate limiting and abuse prevention (mandatory)
- Jailbreak resistance (high risk only)

**Common Gaps:**
- PII detection not implemented
- Guardrails applied inconsistently
- No rate limiting
- Missing harmful content filters

**Example Gap Analysis:**
```markdown
### Safety Guardrails Gap Analysis

| Requirement | Status | Gap | Priority |
|-------------|--------|-----|----------|
| PII Detection | ❌ Not implemented | No PII filter in pipeline | **High** |
| Harmful Content | ✅ Implemented | Using OpenAI Moderation API | None |
| Rate Limiting | ⚠️  Partial | Only per-user, no per-IP | Medium |
| Jailbreak Defense | ❌ Not implemented | No adversarial testing | High |

**Remediation Plan:**
1. **High Priority**: Implement PII detection (Week 1)
2. **High Priority**: Add jailbreak testing (Week 2)
3. **Medium Priority**: Enhance rate limiting (Week 3)
```

---

### 4. Model Governance

**Policy Requirements:**
- Model versioning and tracking
- Change management process
- Rollback procedures
- Performance monitoring

**Common Gaps:**
- No model version tracking
- Manual deployment (no CI/CD)
- Missing rollback plan
- Limited monitoring

---

### 5. Data Management

**Policy Requirements:**
- Data source documentation
- Data quality validation
- PII handling procedures
- Data retention policies

**Common Gaps:**
- Undocumented data sources
- No data quality checks
- PII not identified
- No retention policy

---

## Gap Analysis Templates

### Initial Gap Analysis Template

```markdown
# Initial Policy Gap Analysis
**Project:** [Name]
**Date:** [YYYY-MM-DD]
**Analyst:** [Name]

## 1. Documentation Gaps

### Gap D001: Missing Architecture Diagram
- **Policy:** MRM-AI-003 Section 2.1
- **Severity:** Medium
- **Remediation:** Create diagram in Week 1
- **Owner:** Carol Engineer

### Gap D002: Undocumented Prompt Templates
- **Policy:** MRM-AI-003 Section 2.3
- **Severity:** Medium
- **Remediation:** Document all prompts in Week 1
- **Owner:** Carol Engineer

## 2. Testing Gaps

### Gap T001: Insufficient Test Coverage
- **Policy:** MRM-AI-005 Section 3.1 (High Risk = 1000 queries)
- **Current:** 0 tests
- **Severity:** High
- **Remediation:** Develop test suite (Week 2-4)
- **Owner:** Bob Validator

### Gap T002: No Adversarial Testing
- **Policy:** MRM-AI-005 Section 3.4
- **Severity:** High
- **Remediation:** Create adversarial test dataset (Week 3)
- **Owner:** Bob Validator

## 3. Safety Gaps

### Gap S001: No PII Detection
- **Policy:** DPR-002 Section 1.1 (Mandatory)
- **Severity:** **Critical**
- **Remediation:** Implement PII filter (Week 1)
- **Owner:** Dev Team

### Gap S002: Limited Rate Limiting
- **Policy:** SEC-004 Section 2.2
- **Current:** Per-user only
- **Severity:** Medium
- **Remediation:** Add per-IP limits (Week 2)
- **Owner:** Dev Team

## 4. Governance Gaps

### Gap G001: No Model Versioning
- **Policy:** MRM-AI-007 Section 1.2
- **Severity:** High
- **Remediation:** Implement version tracking (Week 1)
- **Owner:** Dev Team

## Summary

- **Critical Gaps:** 1 (S001)
- **High Gaps:** 3 (T001, T002, G001)
- **Medium Gaps:** 3 (D001, D002, S002)
- **Total:** 7 gaps

**Recommended Action:** Address critical and high gaps before production deployment.
```

---

## Continuous Gap Tracking

### Gap Log Template (`/team_logs/manager/gaps_log.md`)

```markdown
# Policy Gap Tracking Log

| Gap ID | Description | Severity | Status | Owner | Due Date | Notes |
|--------|-------------|----------|--------|-------|----------|-------|
| S001 | No PII detection | Critical | ✅ Resolved | Dev Team | 2025-01-15 | Implemented using Presidio |
| T001 | Insufficient tests | High | 🔄 In Progress | Bob | 2025-01-30 | 400/1000 complete |
| D001 | Missing arch diagram | Medium | ✅ Resolved | Carol | 2025-01-10 | Added to design doc |
| T002 | No adversarial tests | High | ⏳ Pending | Bob | 2025-01-25 | Starting Week 3 |
```

---

## Policy Mapping Best Practices

### 1. Be Specific

❌ **Vague:** "Testing required"
✅ **Specific:** "MRM-AI-005 Section 3.1 requires minimum 1000 test queries for High Risk systems"

### 2. Quote Policy Text

Always include exact policy wording:
```markdown
**Policy Text:** "All AI systems handling personal data MUST implement PII detection and redaction before processing." (DPR-002 Section 1.1)
```

### 3. Document Assumptions

If interpreting policy:
```markdown
**Assumption:** "Minimum 1000 test queries" is interpreted as unique user queries, not including variations or edge cases.
```

### 4. Track Policy Versions

Policy documents change:
```markdown
**Policy Version:** Bank Policies v2.0 (Updated December 2025)
```

---

## Example: Complete Gap Analysis Workflow

### Step 1: Read Policy Documents

```
Read /knowledge/standard/bank_policies_v2.pdf
- Focus on GenAI validation section
- Note all "must", "shall", "required" statements
```

### Step 2: Read Design Documents

```
Read design doc from /data_ingest/
- Understand system capabilities
- Note what's implemented vs planned
```

### Step 3: Analyze Code (if available)

```
Run /aigmv_dcr to analyze codebase
- Verify claimed capabilities
- Identify undocumented behaviors
```

### Step 4: Generate Gap Report

```markdown
Create /team_logs/manager/initial_gaps.md with:
- All identified gaps
- Severity ratings
- Proposed remediation
- Estimated timeline
```

### Step 5: Review with Stakeholders

```
Present gap analysis to:
- Development team (for feasibility)
- Management (for prioritization)
- Policy team (for interpretation)
```

### Step 6: Track Progress

```
Update gap log weekly
Move resolved gaps to "closed" section
Add new gaps as discovered during testing
```

---

## Common Pitfalls

### ❌ Pitfall 1: Generic Gap Statements
"Documentation is incomplete"

### ✅ Better:
"Architecture diagram missing (required by MRM-AI-003 Section 2.1)"

### ❌ Pitfall 2: Ignoring "Should" Requirements
Only tracking "must" requirements

### ✅ Better:
Track "should" as medium severity gaps

### ❌ Pitfall 3: Not Updating Gap Log
Initial analysis only, no tracking

### ✅ Better:
Weekly gap log updates with status changes

---

## Integration with Validation Plan

Gap analysis feeds directly into validation plan:

1. **Identified gaps** → **Test requirements**
2. **Policy mappings** → **Test descriptions**
3. **Gap priorities** → **Test sequencing**

Example:
```
Gap S001 (No PII detection) →
Test T003 (PII Detection Validation) →
Policy DPR-002 Section 1.1
```

---

**Remember:** Policy compliance is not optional. Identify and address gaps early!
