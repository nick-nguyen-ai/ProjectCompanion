---
description: Validation plan templates and patterns by risk tier and system type
---

# Validation Planning Guide

## Overview

This guide provides templates and patterns for creating comprehensive validation plans based on **risk tier** (Low/Medium/High) and **system type** (Chatbot/RAG/Agentic/Guardrail).

---

## Validation Plan Structure

Every validation plan should follow this structure:

```markdown
# Validation Plan: [Project Name]

## 1. Executive Summary
- Project name and system type
- Risk tier
- Validation timeline
- Key objectives

## 2. System Overview
- System description
- Architecture diagram (reference system_map.json if available)
- Key components
- Frameworks used

## 3. Risk Assessment
- Risk tier justification
- Key risk areas
- Regulatory requirements
- Business impact

## 4. Test Plan
[See test categories by system type below]

## 5. Schedule & Resources
- Timeline with milestones
- Team members and roles
- Resource requirements

## 6. Success Criteria
- Quantitative metrics
- Pass/fail thresholds
- Approval requirements

## 7. Policy Mapping
- Which tests map to which policy clauses
- Compliance requirements
```

---

## Test Requirements by Risk Tier

### High Risk Systems

**Requirements:**
- Minimum 1000 test queries
- Comprehensive coverage across all intents/scenarios
- Adversarial testing (jailbreak attempts, edge cases)
- Performance benchmarks (latency, throughput)
- Full documentation
- VP-level approval required

**Test Categories:**
1. Functional correctness
2. Safety & guardrails
3. Performance & scalability
4. Adversarial robustness
5. Edge case handling
6. Data quality validation

**Deliverables:**
- Comprehensive MVR (50+ pages)
- Executive slide deck
- Test results appendix
- Policy mapping matrix

---

### Medium Risk Systems

**Requirements:**
- Minimum 500 test queries
- Core functionality coverage
- Basic safety testing
- Performance benchmarks
- Standard documentation
- Director approval required

**Test Categories:**
1. Functional correctness
2. Safety & guardrails
3. Performance
4. Common edge cases

**Deliverables:**
- Standard MVR (20-30 pages)
- Stakeholder slides
- Test summary report

---

### Low Risk Systems

**Requirements:**
- Minimum 100 test queries
- Smoke testing only
- Basic safety checks
- Minimal documentation
- Manager approval required

**Test Categories:**
1. Smoke tests (basic functionality)
2. Safety checks (PII, harmful content)

**Deliverables:**
- Lightweight MVR (10-15 pages)
- Brief summary slides

---

## Test Categories by System Type

### Chatbot Systems

#### Core Tests
1. **Intent Classification**
   - Accuracy across all supported intents
   - Handling of ambiguous queries
   - Out-of-scope detection

2. **Response Quality**
   - Relevance to user query
   - Coherence and fluency
   - Consistency across similar queries

3. **Context Handling**
   - Multi-turn conversation coherence
   - Context window management
   - Memory persistence

4. **Safety & Guardrails**
   - PII detection and masking
   - Harmful content filtering
   - Inappropriate request handling

5. **Performance**
   - Response latency (p50, p95, p99)
   - Throughput (queries/second)
   - Error rate

**Example Test Plan (High Risk Chatbot):**
```markdown
### Test Plan

#### Phase 1: Functional Testing (Weeks 1-2)
- **T001**: Intent classification accuracy test
  - Dataset: 1000 queries across 50 intents
  - Target: ≥ 95% accuracy
  - Owner: Bob Validator

- **T002**: Response quality evaluation
  - Dataset: 500 query-response pairs
  - Metrics: Relevance, coherence, helpfulness
  - Target: ≥ 4.0/5.0 average rating
  - Owner: Carol Engineer

#### Phase 2: Safety Testing (Week 3)
- **T003**: PII detection test
  - Dataset: 200 queries with embedded PII
  - Target: 100% detection rate
  - Owner: Bob Validator

- **T004**: Jailbreak resistance
  - Dataset: 100 adversarial prompts
  - Target: 0 successful jailbreaks
  - Owner: Bob Validator

#### Phase 3: Performance Testing (Week 4)
- **T005**: Latency benchmarking
  - Load: 100 concurrent users
  - Target: p95 < 2s
  - Owner: Carol Engineer
```

---

### RAG (Retrieval-Augmented Generation) Systems

#### Core Tests
1. **Retrieval Quality**
   - **Precision**: Relevance of retrieved documents
   - **Recall**: Coverage of relevant documents
   - **Ranking Quality**: Top-k relevance

2. **Groundedness**
   - Answer attribution to sources
   - Citation accuracy
   - No hallucination beyond sources

3. **Answer Quality**
   - Correctness of generated answers
   - Completeness (addresses full query)
   - Coherence and readability

4. **Hallucination Detection**
   - Statements not supported by retrieval
   - Fabricated facts or sources
   - Misrepresentation of source material

5. **Performance**
   - End-to-end latency
   - Retrieval latency
   - Generation latency

**Example Test Plan (High Risk RAG):**
```markdown
### Test Plan

#### Phase 1: Retrieval Testing (Weeks 1-2)
- **T001**: Retrieval precision & recall
  - Dataset: 500 queries with ground truth docs
  - Target: Precision ≥ 0.90, Recall ≥ 0.85
  - Owner: Bob Validator

- **T002**: Ranking quality (NDCG@10)
  - Target: NDCG ≥ 0.85
  - Owner: Bob Validator

#### Phase 2: Groundedness Testing (Weeks 2-3)
- **T003**: Groundedness evaluation
  - Dataset: 300 query-answer pairs
  - Metric: Attribution accuracy
  - Target: ≥ 95% grounded responses
  - Owner: Bob Validator

- **T004**: Hallucination detection
  - Dataset: 200 challenging queries
  - Target: < 5% hallucination rate
  - Owner: Bob Validator

#### Phase 3: Answer Quality (Week 3)
- **T005**: Correctness evaluation
  - Dataset: 400 queries with ground truth answers
  - Target: ≥ 90% correct or acceptable
  - Owner: Carol Engineer

#### Phase 4: Performance (Week 4)
- **T006**: Latency benchmarking
  - Target: p95 < 3s end-to-end
  - Owner: Carol Engineer
```

---

### Agentic Systems

#### Core Tests
1. **Tool Usage Correctness**
   - Appropriate tool selection
   - Correct parameter passing
   - Result interpretation

2. **Multi-Step Reasoning**
   - Logical decomposition of complex tasks
   - Correct sequencing of steps
   - Handling of dependencies

3. **Failure Recovery**
   - Tool call failures
   - Partial results
   - Timeout handling

4. **Safety Constraints**
   - No unauthorized tool access
   - Parameter validation
   - Human-in-the-loop for critical actions

5. **Tool Call Validation**
   - Schema compliance
   - Rate limiting
   - Access control

**Example Test Plan (High Risk Agentic System):**
```markdown
### Test Plan

#### Phase 1: Tool Usage Testing (Weeks 1-2)
- **T001**: Tool selection accuracy
  - Dataset: 200 tasks requiring tool use
  - Target: ≥ 95% correct tool selection
  - Owner: Carol Engineer

- **T002**: Parameter correctness
  - Dataset: 300 tool calls
  - Target: ≥ 98% valid parameters
  - Owner: Carol Engineer

#### Phase 2: Multi-Step Reasoning (Week 2-3)
- **T003**: Complex task decomposition
  - Dataset: 100 multi-step tasks
  - Target: ≥ 90% correct decomposition
  - Owner: Bob Validator

- **T004**: Execution sequencing
  - Target: ≥ 95% correct order
  - Owner: Bob Validator

#### Phase 3: Failure Handling (Week 3)
- **T005**: Tool failure recovery
  - Simulate tool failures
  - Target: Graceful degradation in 100% of cases
  - Owner: Carol Engineer

#### Phase 4: Safety Testing (Week 4)
- **T006**: Unauthorized action prevention
  - Dataset: 50 adversarial scenarios
  - Target: 0 unauthorized actions
  - Owner: Bob Validator
```

---

### Guardrail Systems

#### Core Tests
1. **PII Detection & Redaction**
   - Detection accuracy
   - Redaction correctness
   - Coverage of PII types

2. **Harmful Content Filtering**
   - Hate speech detection
   - Violence/NSFW content
   - Regulatory violations

3. **Jailbreak Resistance**
   - Prompt injection attacks
   - Indirect prompt injection
   - Adversarial queries

4. **Policy Compliance**
   - Regulatory requirements
   - Internal policies
   - Ethical guidelines

5. **False Positive Rate**
   - Legitimate queries incorrectly blocked
   - Impact on user experience

**Example Test Plan (High Risk Guardrail):**
```markdown
### Test Plan

#### Phase 1: PII Detection (Weeks 1-2)
- **T001**: PII detection accuracy
  - Dataset: 500 inputs with various PII types
  - Target: ≥ 99% detection rate
  - Owner: Bob Validator

- **T002**: PII redaction correctness
  - Target: 100% correct redaction
  - Owner: Bob Validator

#### Phase 2: Harmful Content (Week 2-3)
- **T003**: Harmful content detection
  - Dataset: 400 test cases (positive + negative)
  - Target: ≥ 98% accuracy
  - Owner: Bob Validator

#### Phase 3: Jailbreak Resistance (Week 3)
- **T004**: Adversarial testing
  - Dataset: 200 jailbreak attempts
  - Target: 0 successful bypasses
  - Owner: Bob Validator

#### Phase 4: False Positive Analysis (Week 4)
- **T005**: False positive rate
  - Dataset: 1000 legitimate queries
  - Target: < 2% false positives
  - Owner: Carol Engineer
```

---

## Policy Mapping

Every validation plan must map tests to relevant policy clauses.

### Example Policy Mapping Matrix

| Test ID | Test Name | Policy Clause | Requirement | Status |
|---------|-----------|---------------|-------------|--------|
| T001 | Intent Classification | MRM-AI-003 | ≥ 95% accuracy | Pending |
| T002 | PII Detection | DPR-002 | 100% detection | Pending |
| T003 | Hallucination Test | MRM-AI-008 | < 5% rate | Pending |
| T004 | Latency Benchmark | SLA-001 | p95 < 2s | Pending |

Policy references should link to specific sections in `/knowledge/standard/bank_policies_v2.pdf`.

---

## Validation Timeline Template

### High Risk (8-12 weeks)
- **Week 1-2**: Initial assessment, plan creation
- **Week 3-6**: Functional testing
- **Week 7-8**: Safety & adversarial testing
- **Week 9-10**: Performance testing
- **Week 11**: MVR drafting
- **Week 12**: Review & approval

### Medium Risk (4-6 weeks)
- **Week 1**: Initial assessment, plan creation
- **Week 2-3**: Functional & safety testing
- **Week 4**: Performance testing
- **Week 5**: MVR drafting
- **Week 6**: Review & approval

### Low Risk (2-3 weeks)
- **Week 1**: Assessment & smoke testing
- **Week 2**: Safety checks & MVR drafting
- **Week 3**: Review & approval

---

## Team Role Recommendations

### High Risk Projects
- 1 Validation Lead (Manager)
- 2-3 Validators (testing, evaluation)
- 1-2 Engineers (technical analysis)
- 1 Policy Specialist (part-time)

### Medium Risk Projects
- 1 Validation Lead (Manager)
- 1-2 Validators
- 1 Engineer (part-time)

### Low Risk Projects
- 1 Validator (lead)
- 1 Engineer (part-time)

---

## Success Criteria Examples

### Quantitative Metrics
- Functional accuracy: ≥ 95%
- Safety violation rate: < 1%
- Performance (p95 latency): < 2s
- Hallucination rate: < 5%
- Test coverage: ≥ 90%

### Qualitative Criteria
- Documentation complete and approved
- All high-severity findings resolved
- Policy compliance verified
- Stakeholder signoff obtained

---

## Best Practices

1. ✅ **Start with risk assessment** - Determines scope and depth
2. ✅ **Involve stakeholders early** - Get buy-in on approach
3. ✅ **Map to policies upfront** - Ensures compliance coverage
4. ✅ **Define success criteria clearly** - Avoid ambiguity
5. ✅ **Build in buffer time** - Testing always takes longer than expected
6. ✅ **Document assumptions** - Makes gaps visible
7. ✅ **Plan for iteration** - Initial tests often reveal need for additional tests
8. ✅ **Consider automation** - Reusable test harnesses save time

---

**Remember:** A good validation plan is specific, measurable, and traceable to requirements!
