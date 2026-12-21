---
id: SPEC-NNNN
title: Title
type: spec
status: draft
owner: Name
created: YYYY-MM-DD
last_reviewed: YYYY-MM-DD
review_by:
assurance_level: AL1
components: []
approved_by:
approved_on:
supersedes: []
superseded_by:
links: []
---
<!-- kit-owned: docs-factory template; delete this line and the guidance comments when you fill the document -->

# Title

<!-- What must be true when this is done, and why. Never how: that goes in plan.md, RFCs and ADRs (§10).
     At most five pages; split the feature when it grows (§6). For: the person who approves it and the agent
     that builds from it. -->

## Context

<!-- Two to four sentences: the problem, who has it, and the link to the PR/FAQ or work item. -->

## Scope

- In scope:
- Out of scope:

## Assurance level

**ALn** because <!-- the consequence of a failure (§7), and the highest level of any component touched -->.

<!-- Regulatory classification when it applies (§13): CRA product class; EU AI Act risk class of any AI component.
     Personal data classes touched, if any. -->

## Requirements

<!-- One requirement per row, in EARS form. The first cell is the ID and nothing else: that row is the only
     definition of the requirement (§5). Verification is one of: test, analysis, inspection, demonstration, proof.
     EARS patterns:
       Ubiquitous:   The <system> shall <response>.
       Event:        When <trigger>, the <system> shall <response>.
       State:        While <state>, the <system> shall <response>.
       Unwanted:     If <unwanted condition>, then the <system> shall <response>.
       Optional:     Where <feature is included>, the <system> shall <response>.
     Security requirements quote the ASVS version and number, e.g. "ASVS 5.0 V6.2.1" (§13). -->

| ID | Requirement | Verification | Priority |
|---|---|---|---|
| REQ-NNNN-01 | When <trigger>, the <system> shall <response>. | test | must |

## Acceptance criteria

<!-- Given/When/Then per requirement; tests are written from these (§18). Quote the REQ ID. -->

```gherkin
# REQ-NNNN-01
Scenario: <name>
  Given <context>
  When <action>
  Then <observable outcome>
```

## Quality scenarios

<!-- Measurable, from ISO/IEC 25010:2023 (performance, reliability, security, ...). Cost and latency budgets for AI
     components belong here (§20). Leave the table out at AL1 if there is nothing measurable to say. -->

| ID | Quality | Stimulus and environment | Response measure | Verification |
|---|---|---|---|---|
| QS-NNNN-01 | performance | <load, in which environment> | <p95 below N ms> | test |

## Traceability

<!-- Kept up to date by the builder and the verifier in the same pull request (§9.3). Evidence is linked, never pasted. -->

| Requirement | Tests, proofs or evals | Status |
|---|---|---|
| REQ-NNNN-01: <short name> | | not started |

## Open questions

<!-- Every question has an owner. A spec with open questions is not approved. -->

## Change log

<!-- After approval, every change is a reviewed pull request that bumps last_reviewed and adds a line here (§8). -->
- YYYY-MM-DD: first draft.
