---
name: factory-plan
description: Write plan.md (approach, contracts, migrations, verification plan, rollout and rollback) and tasks.md (steps small enough for one pull request each) for an approved spec, and check the Definition of Ready. Use for the plan milestone or when someone asks how a spec will be built or wants it broken into tasks.
argument-hint: "[WI-NNNN | SPEC-NNNN]"
allowed-tools: Bash(python3 tools/docs/factory.py:*), Bash(python3 tools/docs/check_docs.py:*), Read, Glob, Grep, Edit, Write
---
<!-- kit-owned: docs-factory -->

# Plan: plan.md and tasks.md

Station Plan (§6). Output: `plan.md` and `tasks.md` in the spec folder. Gate: **reviewed with the spec by a person**
and the Definition of Ready holds.

## 1. Load

The approved spec (not draft: if it is not approved, stop and say so), the accepted RFC and ADRs, the threat model,
the newest handover entry. Search the code for what already exists to extend (§9.2): name the modules you found.

## 2. Write plan.md

Delete the template's guidance and marker. Fill:

- **Approach**: a few paragraphs; link ADRs for each significant decision. If a new significant decision appears,
  stop and run `/factory-adr` for it.
- **Contracts**: every API, event schema and data contract touched, breaking or not (§11). "none" if none.
- **Data and migrations**: "none" if none.
- **Verification plan** (§18): one row per REQ with its method and the evidence it will produce (test name such as
  `test_req_0004_03_<behaviour>`, proof file, eval case, report), and **who writes it**. From AL2 the acceptance
  tests are written by a separate verifier session, never by the implementer (§8, §9.5). Add the evidence the level
  demands (§14 table): AL2+ property-based tests for core logic, mutation floor, fuzzing of outside input; AL3+ model
  check or proof, held-back acceptance tests, deterministic simulation for concurrency.
- **Rollout and rollback**; at AL2+ name the runbook and SLO that must exist before customers use it.
- **Risks**.

## 3. Write tasks.md

One task = one pull request, each naming the REQs it serves, in the exact line format the tools read:

```markdown
- [ ] T-01 Add the expiry rule to the approval service (REQ-0004-02)
```

Order: contracts and migrations first, then thin vertical slices. A task that needs more than a day or touches more
than one component is too big: split it. At AL2+, do not add "write the acceptance tests" as an implementer task:
the `acceptance-tests` milestone covers it.

## 4. Definition of Ready

`python3 tools/docs/factory.py dor SPEC-NNNN` checks the machine part: spec approved, level set, a verification
method for every REQ, plan filled with contracts named, tasks present, threat model active at AL2+. Fix every finding.

## Human gate

Show the person the task list and the verification plan. They confirm the tasks are small enough and the plan is
right; then, in their own terminal:

> `python3 tools/docs/factory.py approve WI-NNNN --milestone plan`

The plan is usually reviewed in the same pull request as any spec change.

## Finish

`/factory-handover` with "Next: AL2+ → /factory-verify tests (fresh session); otherwise /factory-build T-01".
