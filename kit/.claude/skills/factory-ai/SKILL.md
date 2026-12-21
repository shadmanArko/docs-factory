---
name: factory-ai
description: Specify and govern a production AI component (model or agent) - its agent card, its eval suite as the specification (regression, capability, safety and security), pinned model and prompts, budgets, oversight, and the AI system register entry. Use for the agent-card milestone, or whenever a model, prompt, tool or retrieval source of a production AI feature is added or changed.
argument-hint: "[WI-NNNN]"
allowed-tools: Bash(python3 tools/docs/factory.py:*), Bash(python3 tools/docs/check_docs.py:*), Read, Glob, Grep, Edit, Write
---
<!-- kit-owned: docs-factory -->

# AI component: card, evals, register

Rules: §20 (evals as the specification), §13 (AI governance), §9.13 (production agents are pinned and tested).
Output: `docs/agents/AGENT-NNNN-*.md`, an eval suite in `evals/<name>/`, a register entry. Gate: **a person makes
the card active once eval results are in**.

## Steps

1. **Card**: `python3 tools/docs/factory.py new agent "<agent name>" --wi WI-NNNN`. Fill purpose and users; the
   exact pinned model version (never an alias), prompt paths and versions, tools, retrieval sources; permissions and
   the enforcement point for each "never" (§9.9); budgets as QS IDs; oversight and transparency; risk class.
2. **Evals are the requirements**: each requirement of the component is an eval case quoting its REQ ID, with a pass
   criterion. Start with 20 to 50 cases drawn from real failures and real use. Separate suites:
   - `regression`: passes at close to 100 % and gates every release;
   - `capability`: measures progress, retired when it stops discriminating;
   - `safety`: from AL2, prompt injection, data leaks, tool misuse, acting out of scope, refusing what is out of scope.
3. **Graders in order of trust**: code-based first; model-graded only where code cannot judge, calibrated against
   human labels with measured agreement; people validate both. Plan regular transcript reading.
4. **Measure what users feel**: for anything unattended report pass^k (all of k trials succeed); pass@k only where a
   person picks from candidates.
5. **Register**: add or update the row in the workspace's AI system register (`<workspace>:AIR-NNNN`): purpose, EU AI
   Act risk class, transparency, oversight, data, card. If the register is in another repository, give the person
   the row to add there.
6. **Threat model**: make sure it covers the OWASP LLM and Agentic Top 10 and MITRE ATLAS for this component
   (`/factory-design threat-model`). A red-team pass precedes launch (AL2+).

## Any later change

A pull request that changes a model, prompt, tool or retrieval source includes the eval results, before and after.
Every production failure becomes an eval case before it is fixed.

## Human gate

> In your own terminal, after reading the eval results: `python3 tools/docs/factory.py approve AGENT-NNNN`

## Finish

`/factory-handover` with the eval pass rates and what is still missing.
