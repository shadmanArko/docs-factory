---
id: ARCH-NNNN
title: Title
type: architecture
status: draft
owner: Name
created: YYYY-MM-DD
last_reviewed: YYYY-MM-DD
review_by:
assurance_level: AL1
components: []
links: []
---
<!-- kit-owned: docs-factory template; delete this line and the guidance comments when you fill the document -->

# Title

<!-- The architecture description of this repository or system: arc42 sections with C4 diagrams (§3, ISO/IEC/IEEE
     42010). It sets the assurance level of every component (§7); a level changes only by an ADR. From AL3 up it
     holds the assurance case (§19). Keep each section short and link to ADRs for the reasons. -->

## 1. Introduction and goals

<!-- What the system does, its top three quality goals, its stakeholders. -->

## 2. Constraints

## 3. Context (C4 level 1)

```mermaid
flowchart LR
  user[Person] --> sys[This system]
  sys --> ext[External system]
```

## 4. Solution strategy

<!-- The few decisions that shape everything; link their ADRs. -->

## 5. Building blocks (C4 levels 2 and 3)

| Component | Responsibility | Assurance level | Owner | Decided in |
|---|---|---|---|---|
| | | AL1 | | ADR-NNNN |

## 6. Runtime views

<!-- The important flows as Mermaid sequence diagrams. -->

## 7. Deployment

## 8. Cross-cutting concepts

<!-- Security, tenancy, personal data, observability, error handling, AI components. -->

## 9. Architecture decisions

<!-- A list of ADR IDs with one line each. The ADRs hold the content. -->

## 10. Quality requirements

<!-- Link the quality scenarios (QS IDs) in the specs. -->

## 11. Risks and technical debt

## 12. Assurance case

<!-- Required from AL3 (§19). Claims CL-NN, the argument for each, and links to evidence (tests, proofs, evals,
     analyses), in Goal Structuring Notation. List every proof assumption that was approved. Remove this section
     below AL3. -->

| Claim | Argument | Evidence | Assumptions |
|---|---|---|---|
| CL-01: <!-- e.g. a tenant never reads another tenant's data --> | | | |

## 13. Glossary

<!-- Or link the reference guide that holds it. -->
