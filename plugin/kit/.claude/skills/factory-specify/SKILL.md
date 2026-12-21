---
name: factory-specify
description: Write or change a feature spec (spec.md) with the person - EARS requirements with REQ IDs, Given/When/Then acceptance criteria, measurable quality scenarios, the assurance level and a verification method per requirement. Use for the specify milestone, or whenever someone wants to define what a feature must do before code is written.
argument-hint: "[WI-NNNN | SPEC-NNNN]"
allowed-tools: Bash(python3 tools/docs/factory.py:*), Bash(python3 tools/docs/check_docs.py:*), Read, Glob, Grep, Edit, Write
---
<!-- kit-owned: docs-factory -->

# Specify: the spec

Station Specify (§6). Output: `docs/specs/SPEC-NNNN-slug/spec.md` (plus empty `plan.md`, `tasks.md`). It says
**what and why, never how**, in at most five pages. Gate: **approved by a person**; every requirement verifiable.
No code is written before this gate (§1.2).

## 1. Load

The work item (`$ARGUMENTS`), its accepted PR/FAQ if any, its newest handover entry, and the components it touches
in `docs/architecture/`. If `$ARGUMENTS` is a SPEC ID, you are changing an existing spec: read its change log, and
if it is approved, every change needs a line in `## Change log` and a reviewed pull request (§8).

## 2. Interview (one or two rounds, at most four questions each)

Ask only what the documents do not answer:

- Actors and triggers: who or what starts each behaviour?
- The unhappy paths: what must happen on invalid input, timeouts, missing permissions, duplicates?
- Measurable qualities: how fast, how available, how many, how much may it cost per call?
- Personal data, money, security or tenancy involved? (Confirms or raises the assurance level.)
- What is explicitly out of scope?

## 3. Create and draft

`python3 tools/docs/factory.py new spec "<feature title>" --wi WI-NNNN`

Draft with these rules (details and examples: [references/ears.md](references/ears.md)):

- **One requirement per row**, EARS form, ID `REQ-NNNN-NN` alone in the first cell: that row is its only definition
  (§5). Number in order; never reuse a number, even after deleting a row.
- **Every requirement is verifiable** and names its method: test, analysis, inspection, demonstration or proof. At
  AL3+, critical properties (isolation, authorization, money, protocols) are marked for model check or proof (§19).
- **Acceptance criteria** as Given/When/Then, each quoting its REQ ID (§18). Unhappy paths get scenarios too.
- **Quality scenarios** `QS-NNNN-NN` with a number and a unit (ISO/IEC 25010). Cost and latency budgets for AI parts.
- **Security** requirements quote the ASVS version and number at the level that matches the AL (§13).
- **Regulatory classification** when it applies (CRA class, EU AI Act risk class, personal data classes).
- No design: no class names, tables, endpoints or libraries. Those go in `plan.md`, RFCs, ADRs.
- Unknowns go in `## Open questions` with an owner. Fill the traceability table with every REQ, status
  "not started". Delete guidance comments and the marker line.

## 4. Self-check (fix before showing)

- [ ] Each requirement is singular, unambiguous, testable, and uses "shall" once.
- [ ] No requirement hides a design decision.
- [ ] Every REQ has a verification method and at least one acceptance scenario.
- [ ] The assurance level is the highest of any component touched, with its reason.
- [ ] Five pages or less; otherwise propose splitting the feature into two work items.
- [ ] `python3 tools/docs/check_docs.py --files <spec.md>` is clean.

## 5. Review with the person

Set `status: in-review`. Show the person the requirement table and open questions (not the whole file), ask them to
correct wording, add missing cases and answer open questions. Apply every change. Repeat until there are no open
questions.

## Human gate

> SPEC-NNNN is ready for your approval. Approve it in your own terminal:
> `python3 tools/docs/factory.py approve SPEC-NNNN`
> From then on it is frozen: changes go through a reviewed pull request with a change-log line.

If the change crosses repositories, touches a contract, data, security or tenancy, or is AL3+, the design station
comes next (`/factory-design`); otherwise `/factory-plan`. The work item's route already says which.

## Finish

`/factory-handover`: list the REQ range, the open questions closed, and "Next: approval of SPEC-NNNN".
