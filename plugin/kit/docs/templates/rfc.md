---
id: RFC-NNNN
title: Title
type: rfc
status: draft
owner: Name
created: YYYY-MM-DD
last_reviewed: YYYY-MM-DD
assurance_level: AL2
approved_by:
approved_on:
supersedes: []
superseded_by:
links: []
---
<!-- kit-owned: docs-factory template; delete this line and the guidance comments when you fill the document -->

# Title

<!-- A design proposal for a change that crosses repositories, adds a contract, touches data, security or tenancy,
     or is AL3+ (§6). For: the people who must agree before it is built. Lead with the proposal. Each significant
     decision it settles becomes an ADR. -->

## Summary

<!-- Three sentences: what we propose, which spec it serves, what changes for whom. -->

## Context and goals

- Spec: <!-- SPEC-NNNN and the requirements this design satisfies -->
- Goals:
- Non-goals:

## Proposal

<!-- The design. A C4 container or component view in Mermaid when it helps; at most about 15 boxes (§10). -->

```mermaid
flowchart LR
  A[Client] --> B[Service]
```

## Contracts and data

<!-- New or changed APIs, events, data contracts; breaking or not (§11). Data classes touched (§13). -->

## Security, privacy and tenancy

<!-- What changes at trust boundaries. Link the threat model (TM-NNNN); do not repeat it. -->

## Alternatives considered

| Option | Why not |
|---|---|
| | |

## Verification

<!-- How the design itself is checked: at AL3+ the critical properties, the formal statement and the model check or
     proof planned (§19). -->

## Rollout, migration and rollback

## Open questions

<!-- Each with an owner and a date. Discussion happens in the pull request; decisions are copied here. -->

## Decision

<!-- Filled by the approving person with factory.py approve. List the ADRs this produced. -->
