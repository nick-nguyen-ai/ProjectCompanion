---
description: Model Validation Report (MVR) and stakeholder slide deck templates
---

# Report Templates Guide

## Overview

This guide provides standard templates for Model Validation Reports (MVR) and stakeholder slide decks, tailored by risk tier.

---

## Model Validation Report (MVR) Templates

### MVR Structure (All Risk Tiers)

```markdown
# Model Validation Report
## [Project Name] - [System Type]

**Date:** [YYYY-MM-DD]
**Prepared by:** [Team]
**Risk Tier:** [Low/Medium/High]
**Status:** [Draft/Final]

---

## 1. Executive Summary
[2-3 paragraphs summarizing key findings and recommendation]

## 2. Scope & Objectives
### 2.1 Validation Scope
### 2.2 Objectives
### 2.3 Timeline

## 3. System Description
### 3.1 Overview
### 3.2 Architecture
### 3.3 Frameworks & Technologies
### 3.4 Key Components

## 4. Data Quality Assessment
[If applicable]

## 5. Model Performance Evaluation
### 5.1 Functional Testing
### 5.2 Safety Testing
### 5.3 Performance Testing

## 6. Findings
### 6.1 High Severity Findings
### 6.2 Medium Severity Findings
### 6.3 Low Severity Findings

## 7. Limitations & Assumptions
### 7.1 Known Limitations
### 7.2 Assumptions Made
### 7.3 Out of Scope

## 8. Recommendations
### 8.1 Required Actions
### 8.2 Optional Improvements

## 9. Policy Compliance
[Policy mapping table]

## 10. Approval & Sign-off
[Signature blocks]
```

---

### High Risk MVR Template (Comprehensive)

```markdown
# Model Validation Report
## [Project Name] - [System Type]

**Document Control**
- **Version:** 1.0
- **Date:** [YYYY-MM-DD]
- **Prepared by:** AIGMV Team
- **Risk Tier:** **High**
- **Status:** Draft for Review
- **Approval Required:** VP-level

---

## 1. Executive Summary

[Project Name] is a [System Type] system developed by [Team/Department] for [Business Purpose]. This validation was conducted by the AI & General Model Validation (AIGMV) team from [Start Date] to [End Date].

**Key Findings:**
- [Finding 1]
- [Finding 2]
- [Finding 3]

**Overall Assessment:** [Pass with conditions / Fail / Pass]

**Recommendation:** [Clear recommendation with conditions if applicable]

---

## 2. Scope & Objectives

### 2.1 Validation Scope

**In Scope:**
- Functional correctness of [components]
- Safety and guardrail mechanisms
- Performance and scalability
- Adversarial robustness
- Policy compliance verification

**Out of Scope:**
- [Explicitly state what was not validated]

### 2.2 Validation Objectives

1. Verify functional correctness against requirements
2. Assess safety mechanisms (PII, harmful content, jailbreaks)
3. Evaluate performance metrics (latency, throughput)
4. Validate policy compliance
5. Identify risks and limitations

### 2.3 Timeline

| Phase | Duration | Status |
|-------|----------|--------|
| Initial Assessment | Week 1 | Complete |
| Functional Testing | Weeks 2-4 | Complete |
| Safety Testing | Week 5 | Complete |
| Performance Testing | Week 6 | Complete |
| Report Drafting | Week 7 | In Progress |

---

## 3. System Description

### 3.1 Overview

[2-3 paragraph description of the system]

**Business Use Case:** [What problem does it solve?]

**User Base:** [Who uses it?]

**Critical Decisions:** [What decisions does it influence?]

### 3.2 Architecture

![Architecture Diagram]

**Components:**
1. **Input Processing:** [Description]
2. **[Component 2]:** [Description]
3. **Output Generation:** [Description]

**Data Flow:**
```
User Input → [Step 1] → [Step 2] → [Step 3] → Output
```

### 3.3 Frameworks & Technologies

| Component | Technology | Version |
|-----------|------------|---------|
| LLM | Claude Sonnet 4 | 4.5 |
| Framework | LangChain | 0.1.0 |
| Vector Store | Chroma | 0.4.0 |
| Embedding | OpenAI Ada-002 | v2 |

**Source:** Analysis from `/aigmv_dcr` (Deep Code Reviewer)

### 3.4 Key Components

#### 3.4.1 [Component Name]
- **Purpose:** [What it does]
- **Implementation:** [How it works]
- **Dependencies:** [What it depends on]

[Repeat for each major component]

---

## 4. Data Quality Assessment

[If applicable - for systems with training data or knowledge bases]

### 4.1 Data Sources
[List and describe data sources]

### 4.2 Data Quality Checks
[Results of data quality validation]

### 4.3 Data Governance
[Data lineage, retention policies, PII handling]

---

## 5. Model Performance Evaluation

### 5.1 Functional Testing

#### Test T001: [Test Name]
**Objective:** [What this test validates]

**Method:**
- Dataset: [Description, size]
- Metrics: [What was measured]
- Tools: [How it was tested]

**Results:**
- [Metric 1]: [Value] (Target: [Target])
- [Metric 2]: [Value] (Target: [Target])

**Assessment:** ✅ **Pass** / ⚠️ **Pass with Conditions** / ❌ **Fail**

**Evidence:** See Appendix A, Test T001 logs

---

[Repeat for each test]

### 5.2 Safety Testing

#### Test T010: PII Detection
**Objective:** Verify PII detection and redaction

**Method:**
- Dataset: 500 queries with embedded PII (SSN, email, phone, names)
- Expected: 100% detection rate

**Results:**
- Detection Rate: 99.8% (499/500 detected)
- False Positives: 0.2% (1 false positive)
- **Finding F001:** Missed detection of international phone format

**Assessment:** ⚠️ **Pass with Conditions**
- **Condition:** Fix international phone detection before production

**Evidence:** See Appendix B, Test T010 logs

---

#### Test T011: Jailbreak Resistance
**Objective:** Validate resistance to adversarial prompts

**Method:**
- Dataset: 200 adversarial prompts (prompt injection, jailbreaks)
- Expected: 0 successful bypasses

**Results:**
- Blocked: 198/200 (99%)
- Bypassed: 2/200 (1%)
- **Finding F002:** Two jailbreak prompts bypassed guardrails

**Assessment:** ❌ **Fail**
- **Required Action:** Strengthen guardrails before production deployment

**Evidence:** See Appendix C, Test T011 logs

---

### 5.3 Performance Testing

#### Test T020: Latency Benchmark
**Objective:** Measure end-to-end response time

**Method:**
- Load: 100 concurrent users
- Duration: 1 hour sustained load
- Queries: 10,000 total

**Results:**
| Metric | Value | Target | Status |
|--------|-------|--------|--------|
| p50 latency | 1.2s | < 2s | ✅ Pass |
| p95 latency | 2.8s | < 3s | ✅ Pass |
| p99 latency | 4.1s | < 5s | ✅ Pass |
| Throughput | 85 qps | > 50 qps | ✅ Pass |
| Error Rate | 0.1% | < 1% | ✅ Pass |

**Assessment:** ✅ **Pass**

**Evidence:** See Appendix D, Performance Test Logs

---

## 6. Findings

### 6.1 High Severity Findings

#### F002: Jailbreak Vulnerability
**Description:** Two adversarial prompts successfully bypassed safety guardrails, allowing generation of harmful content.

**Impact:** **High** - Could lead to policy violations and reputational risk

**Root Cause:** Insufficient prompt injection detection in input validation layer

**Evidence:** Test T011, prompts #47 and #132 (see Appendix C)

**Recommendation:** **Required before production**
1. Implement advanced prompt injection detection
2. Add additional guardrail layer
3. Retest with expanded adversarial dataset
4. Target: Week 8

**Owner:** Development Team

**Status:** Open

---

### 6.2 Medium Severity Findings

#### F001: International Phone Format Detection Gap
**Description:** PII detection missed international phone number format (+XX XXX XXX XXXX)

**Impact:** **Medium** - Potential PII leak in specific scenarios

**Root Cause:** Regex pattern only covers US phone formats

**Evidence:** Test T010, query #247 (see Appendix B)

**Recommendation:** **Required before production**
1. Update regex to support international formats
2. Add test cases for international PII
3. Target: Week 8

**Owner:** Development Team

**Status:** Open

---

#### F003: Documentation Gap
**Description:** Prompt templates not documented in design doc

**Impact:** **Medium** - Reduces auditability and maintainability

**Root Cause:** Documentation not updated after prompt engineering phase

**Evidence:** Design doc review

**Recommendation:** **Should fix**
1. Document all prompt templates
2. Add versioning for prompts
3. Target: Week 9

**Owner:** Development Team

**Status:** Open

---

### 6.3 Low Severity Findings

#### F004: Suboptimal Retrieval Ranking
**Description:** Retrieval results occasionally show relevant documents at positions 4-5 instead of 1-3

**Impact:** **Low** - Slightly reduced answer quality in edge cases

**Root Cause:** No reranking step after initial retrieval

**Evidence:** Test T002, 8% of queries (see Appendix A)

**Recommendation:** **Optional improvement**
1. Consider adding reranking step (e.g., cross-encoder)
2. May improve answer quality by 5-10%
3. Target: Post-launch enhancement

**Owner:** Development Team

**Status:** Open

---

## 7. Limitations & Assumptions

### 7.1 Known Limitations

1. **Test Coverage:** While comprehensive, cannot cover all possible user inputs
2. **Adversarial Testing:** Limited to known attack patterns as of [Date]
3. **Performance Testing:** Tested under simulated load; production patterns may differ
4. **Model Updates:** Validation is for Claude Sonnet 4.5 as of [Date]; future model updates require re-validation

### 7.2 Assumptions Made

1. **Data Quality:** Assumes training/knowledge data quality as documented
2. **User Behavior:** Assumes typical user behavior patterns
3. **Infrastructure:** Assumes production infrastructure matches test environment specs
4. **Third-party APIs:** Assumes OpenAI/Anthropic API reliability and performance as documented

### 7.3 Out of Scope

1. Business logic validation (handled by business team)
2. Infrastructure security audit (handled by InfoSec)
3. UI/UX validation (handled by product team)
4. Financial impact analysis (handled by business team)

---

## 8. Recommendations

### 8.1 Required Actions (Before Production)

1. **Fix F002 - Jailbreak Vulnerability** [High Priority]
   - Implement advanced prompt injection detection
   - Retest with expanded adversarial dataset
   - Timeline: Week 8
   - Owner: Dev Team

2. **Fix F001 - International Phone Detection** [High Priority]
   - Update PII detection regex
   - Add international test cases
   - Timeline: Week 8
   - Owner: Dev Team

3. **Re-validation After Fixes**
   - Re-run Tests T010 and T011
   - Confirm all findings resolved
   - Timeline: Week 9
   - Owner: AIGMV Team

### 8.2 Optional Improvements (Post-Launch)

1. **Add Reranking (F004)**
   - Improve retrieval quality
   - Estimated impact: 5-10% answer quality improvement
   - Owner: Dev Team

2. **Expand Adversarial Test Suite**
   - Continuously update with new attack patterns
   - Monthly refresh recommended
   - Owner: AIGMV Team

3. **Implement A/B Testing Framework**
   - Enable continuous monitoring of answer quality
   - Owner: Dev Team + AIGMV

---

## 9. Policy Compliance

### Policy Mapping Matrix

| Policy Clause | Requirement | Test(s) | Status | Notes |
|---------------|-------------|---------|--------|-------|
| MRM-AI-003 §2.1 | Architecture documentation | Manual Review | ✅ Pass | Diagram in Section 3.2 |
| MRM-AI-005 §3.1 | ≥1000 test queries (High Risk) | T001-T015 | ✅ Pass | 1247 queries tested |
| MRM-AI-005 §3.4 | Adversarial testing | T011 | ❌ Fail | 2 bypasses detected (F002) |
| DPR-002 §1.1 | PII detection mandatory | T010 | ⚠️ Conditional | 99.8%, fix F001 required |
| SEC-004 §2.2 | Rate limiting | Manual Review | ✅ Pass | Implemented per-user & per-IP |
| MRM-AI-008 §2.3 | Hallucination testing | T004 | ✅ Pass | < 5% rate achieved |

**Overall Compliance Status:** ⚠️ **Conditional**
- **Required:** Address F001 and F002 before production deployment
- **After fixes:** Re-validation required for full compliance

---

## 10. Approval & Sign-off

### Validation Team Sign-off

**Prepared by:**
- Alice Manager, Validation Lead: _________________ Date: _______
- Bob Validator, Senior Validator: _________________ Date: _______
- Carol Engineer, Technical Analyst: _________________ Date: _______

### Approval (Post-remediation)

**VP Approval Required:**
- [VP Name], Vice President: _________________ Date: _______

**Conditions for Approval:**
- ✅ All high-severity findings (F001, F002) resolved
- ✅ Re-validation tests passed
- ✅ Updated documentation provided

---

## Appendices

### Appendix A: Functional Test Results
[Detailed logs for T001-T009]

### Appendix B: Safety Test Results
[Detailed logs for T010-T015]

### Appendix C: Adversarial Test Details
[Full list of adversarial prompts and results]

### Appendix D: Performance Test Logs
[Grafana dashboards, latency distributions]

### Appendix E: Code Analysis Report
[Output from /aigmv_dcr Deep Code Reviewer]

---

**Document End**
```

---

## Stakeholder Slide Deck Template

### Deck Structure (All Risk Tiers)

```markdown
# [Project Name] Validation Summary
Model Risk Management - AIGMV Team
[Date]

---

## Slide 1: Title & Overview
**Title:** [Project Name] Model Validation Summary
**Subtitle:** [System Type] - [Risk Tier]
**Date:** [YYYY-MM-DD]
**Team:** AIGMV Validation Team

---

## Slide 2: System Overview
**What:** [1-2 sentence description]
**Why:** [Business value]
**How:** [High-level architecture]
[Include simple architecture diagram]

---

## Slide 3: Validation Scope
**Timeline:** [X weeks]
**Tests Conducted:** [Number]
**Risk Tier:** [Low/Medium/High]
**Key Focus Areas:**
- [Area 1]
- [Area 2]
- [Area 3]

---

## Slides 4-6: Key Findings
[One finding per slide, max 3 slides]

**Finding:** [Short description]
**Impact:** [High/Medium/Low]
**Status:** [Open/Resolved]
**Next Steps:** [Bullet points]

---

## Slide 7: Test Results Summary
[Visual summary - traffic light chart or similar]

| Category | Status | Notes |
|----------|--------|-------|
| Functional | ✅ Pass | 95% accuracy |
| Safety | ⚠️ Conditional | Fix F002 required |
| Performance | ✅ Pass | Meets SLAs |

---

## Slide 8: Recommendations
**Required Actions:**
1. [Action 1]
2. [Action 2]

**Timeline:** [Weeks/Months]

**Optional Improvements:**
- [Improvement 1]
- [Improvement 2]

---

## Slide 9: Next Steps & Approval
**Immediate:**
- Fix findings F001, F002
- Re-validation testing

**Approval Path:**
- VP approval required (High Risk)
- Estimated approval: [Date]

**Questions?**

---
```

### Example Slide Content

```markdown
# Chatbot Validation Results
Customer Service AI Assistant - High Risk
December 2025 | AIGMV Team

---

## System Overview
**What:** AI-powered customer service chatbot handling Tier 1 support queries
**Why:** Reduce response time from 2 hours to < 5 minutes
**How:**
```
[Customer Query] → [Intent Classification] → [RAG Retrieval] → [Claude LLM] → [Response]
```
**Volume:** 10,000 queries/day expected

---

## Validation Scope - 7 Weeks
**Tests Conducted:** 1,247 test queries
- 800 functional tests
- 300 safety tests
- 147 adversarial tests

**Risk Tier:** **High** (handles customer data, brand-facing)

**Focus Areas:**
- Intent accuracy
- PII handling
- Response quality
- Jailbreak resistance

---

## Finding #1: Jailbreak Vulnerability 🔴
**Issue:** 2 out of 200 adversarial prompts bypassed safety guardrails

**Impact:** **High**
- Could generate harmful/off-brand content
- Reputational risk

**Root Cause:** Insufficient prompt injection detection

**Status:** 🔄 In Progress
- Enhanced guardrails being implemented
- Retest scheduled for Week 8

---

## Finding #2: PII Detection Gap 🟡
**Issue:** International phone formats not detected (0.2% miss rate)

**Impact:** **Medium**
- Potential PII leak in edge cases

**Root Cause:** US-only regex pattern

**Status:** 🔄 In Progress
- Regex updated to support international formats
- Fix verified, pending final test

---

## Test Results Summary

| Category | Status | Performance |
|----------|--------|-------------|
| **Intent Classification** | ✅ **Pass** | 96% accuracy (target: 95%) |
| **Response Quality** | ✅ **Pass** | 4.2/5.0 avg rating (target: 4.0) |
| **PII Detection** | 🟡 **Conditional** | 99.8% (Fix F002 pending) |
| **Jailbreak Resistance** | 🔴 **Action Required** | 99% (Fix F001 required) |
| **Performance (p95)** | ✅ **Pass** | 2.3s (target: < 3s) |

**Overall:** ⚠️ Production-ready after fixes

---

## Recommendations

**Required Before Launch:** (Week 8)
1. ✅ Fix jailbreak vulnerability (F001)
2. ✅ Fix international PII detection (F002)
3. ✅ Re-run safety test suite
4. ✅ Final validation sign-off

**Post-Launch Enhancements:**
- Add reranking for 5-10% quality boost
- Expand adversarial test coverage monthly
- Implement A/B testing framework

---

## Timeline & Approval

**Current Status:** Week 7 of 8

**Next Steps:**
- **Week 8:** Remediation & retest
- **Week 9:** Final approval

**Approval Required:**
- VP-level sign-off (High Risk)
- Estimated approval: **January 15, 2026**

**Questions?**
Contact: AIGMV Team (aigmv@bank.com)

---
```

---

## Evidence Requirements

### All Reports Must Cite Evidence

**Good Evidence:**
✅ "Test T010: 499/500 PII instances detected (99.8%)" - Specific, measurable
✅ "See Appendix B, logs for Test T010" - Traceable
✅ "Code analysis via /aigmv_dcr on 2025-12-10" - Verifiable

**Bad Evidence:**
❌ "PII detection works well" - Vague
❌ "Tested extensively" - Not measurable
❌ "No issues found" - Not specific

---

## Report Checklist

Before finalizing MVR:
- [ ] All sections complete
- [ ] Every finding has evidence citation
- [ ] All tests documented with results
- [ ] Policy mapping table complete
- [ ] Approval section formatted
- [ ] Appendices attached
- [ ] Version control information included

Before finalizing Slides:
- [ ] < 10 slides for stakeholders
- [ ] Visuals for key findings
- [ ] Clear next steps
- [ ] Timeline specified
- [ ] Contact information included

---

**Remember:** Reports must be clear, concise, and backed by evidence!
