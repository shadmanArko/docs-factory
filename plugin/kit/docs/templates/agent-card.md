---
id: AGENT-NNNN
title: Title
type: agent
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

<!-- The card of one production AI model or agent (§20). Its behaviour is specified by its eval suite in evals/; this
     card says what it is, what it may do and how it is overseen. Reviewed every 3 months. -->

## Purpose and users

## Model and prompts

| Item | Pinned version |
|---|---|
| Model | <!-- exact version, never an alias --> |
| System prompt | <!-- path and version --> |
| Tools | |
| Retrieval sources | |

## Permissions and boundaries

<!-- What it may read, which tools have outside effects, what it must never do, and the enforcement point for each
     (§9.9). Untrusted text never shares a context with private data and outside effects (§9.8). -->

## Evals (the specification)

| Suite | Path | Pass criterion | Last result |
|---|---|---|---|
| Regression | `evals/<name>/regression` | pass^k ≥ <!-- --> | |
| Safety and security | `evals/<name>/safety` | | |

## Cost and latency budgets

<!-- QS IDs from the spec. -->

## Human oversight and transparency

<!-- Who reviews what, how users are told they deal with AI, how generated content is marked (§13). -->

## Risk classification

<!-- EU AI Act risk class and the AI system register entry (AIR-NNNN). -->

## Known limitations and failure log

<!-- Each production failure becomes an eval case before it is fixed. -->
