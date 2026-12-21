---
id: TM-NNNN
title: Title
type: threat-model
status: draft
owner: Name
created: YYYY-MM-DD
last_reviewed: YYYY-MM-DD
review_by:
assurance_level: AL2
components: []
links: []
---
<!-- kit-owned: docs-factory template; delete this line and the guidance comments when you fill the document -->

# Title

<!-- Required before building anything at AL2+ and for every new trust boundary (§13). It answers the four questions
     of the Threat Modeling Manifesto. Security-sensitive details (unfixed weaknesses, detection rules) go in a
     private channel, never here. -->

## 1. What are we working on?

<!-- Scope, assets, actors, data classes and a data-flow diagram with the trust boundaries marked. -->

```mermaid
flowchart LR
  subgraph Internet
    u[User]
  end
  subgraph Trust boundary: service
    api[API] --> db[(Database)]
  end
  u --> api
```

## 2. What can go wrong?

<!-- STRIDE for security; LINDDUN for personal data; OWASP Top 10 for LLM Applications and for Agentic
     Applications plus MITRE ATLAS where AI is involved; a hazard analysis (STPA or FMEA) where people can be harmed. -->

| ID | Threat or hazard | Category | Element | Likelihood | Impact |
|---|---|---|---|---|---|
| TH-01 | | STRIDE: S | | | |

## 3. What are we going to do about it?

| Threat | Mitigation | Requirement | Verified by | State |
|---|---|---|---|---|
| TH-01 | | REQ-NNNN-NN: <!-- short name --> | | open |

## 4. Did we do a good job?

<!-- Who reviewed it, what was missed last time, when it is looked at again. -->
