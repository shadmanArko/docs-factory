---
name: factory-operate
description: Write the operating documents for anything that can page someone - runbooks (step-by-step procedures per alert) and SLOs (indicator, objective, error budget policy, alerts). Use for the runbook and slo milestones, before customers use an AL2+ feature, or when someone asks how to operate, monitor or alert on a service.
argument-hint: "[WI-NNNN] [runbook | slo]"
allowed-tools: Bash(python3 tools/docs/factory.py:*), Bash(python3 tools/docs/check_docs.py:*), Read, Glob, Grep, Edit, Write
---
<!-- kit-owned: docs-factory -->

# Operate: runbooks and SLOs

Station Operate (§6). Output: `docs/slo/SLO-NNNN-*.md` and `docs/runbooks/RB-NNNN-*.md`. Gate: **a runbook exists
before customers use the feature**; a person makes them active.

## SLO first (`factory.py new slo "<service>: <what users care about>" --wi WI-NNNN`)

1. Ask the person (one round): who are the users, what do they notice when it is broken, what availability or
   latency did the spec's quality scenarios promise (QS IDs)?
2. Indicator as an exact ratio of good to valid events and where it is measured; objective and window; error budget
   policy (what happens when it is spent, who decides); burn-rate alerts, each pointing to a runbook.

## A runbook per alert (`factory.py new runbook "<alert or task>" --wi WI-NNNN`)

Written for a tired person at 3 a.m.: when to use it (alert name, SLO link); user impact; numbered diagnose steps
with exact commands or dashboard names and what "good" looks like; the fastest safe mitigation first; how to verify
recovery; escalation; the postmortem rule. No secrets, hostnames or IP addresses (§10): name the secret's key and the
dashboard. Update an existing runbook rather than duplicating it.

## Self-check

- [ ] Every alert in the SLO points to an existing runbook.
- [ ] Every command was run once in staging, or is marked "untested".
- [ ] `python3 tools/docs/check_docs.py --files <file>` is clean.

## Human gate

> The on-call owner reviews them and makes them active, in their own terminal:
> `python3 tools/docs/factory.py approve SLO-NNNN` and `python3 tools/docs/factory.py approve RB-NNNN`
> Runbooks are reviewed every 3 months, SLOs every 6 (§3); the approval sets `review_by`.

## Finish

`/factory-handover`.
