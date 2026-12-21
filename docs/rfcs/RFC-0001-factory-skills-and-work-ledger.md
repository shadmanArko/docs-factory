---
id: RFC-0001
title: Station skills, work items and handovers for the factory line
type: rfc
status: accepted
owner: Shadman Arko
created: 2026-12-21
last_reviewed: 2026-12-21
assurance_level: AL1
approved_by: Shadman Arko
approved_on: 2026-12-21
supersedes: []
superseded_by:
links: []
---

# Station skills, work items and handovers for the factory line

## Summary

Kit 2.0.0 describes the factory line well, but a person or an agent has to hold all of it in their head to follow
it, and nothing records where a change stands or who acts next. This RFC adds kit 2.1.0: a **work item** per change
with a computed **route**, an append-only **gate log** and a **handover log**; a CLI (`tools/docs/factory.py`)
that keeps them; one **Agent Skill per station** that walks a person and their agent through it and stops at every
person's decision; and **guard hooks** that make "agents draft, people decide" true. It is a minor version: no
existing document fails.

## Context and goals

- Goals: a newcomer can take an idea to production by following prompts; any session (person, Claude Code, Codex)
  resumes in under a minute from a short board and the last handover; every gate a person owns is visibly theirs;
  the rules stay in the constitution and are enforced by tools, not restated (§1.4, §1.10).
- Non-goals: replacing the issue tracker for prioritisation; changing any assurance-level rule.

## Proposal

1. **Work item** (`work-item`, `WI-NNNN`, `docs/work/`): the Intake station's output. Statuses `proposed`, `active`,
   `blocked`, `done`, `dropped`; agents may set `proposed` and `blocked`. Keys `change_kind` and `route`.
2. **Route**: computed from change kind and assurance level (§7 tables) by `docslib.route_for`. A milestone is done
   when its documents say so (spec approved, runbook active, tasks checked, a released changelog section); the
   rest close by a gate-log line written by `factory.py pass` (agent gates after machine checks) or
   `factory.py approve` (people only: refuses inside an agent session and without a terminal).
3. **Handover log** in each work item, newest first, ten entries kept: did, next, blocked, files, open questions,
   person, agent and model, session. `factory.py status --brief` prints the board every session reads first.
4. **Task claims** as a suffix on the `tasks.md` line (`· claimed: Name/agent date`), one per person or session.
5. **Skills**: `factory` (conductor), `factory-intake`, `-shape`, `-specify`, `-design`, `-adr`, `-plan`, `-build`,
   `-verify` (forked context: the independent verifier), `-review`, `-release`, `-operate`, `-learn`, `-ai`,
   `-handover`, `-health`, `-init`. Installed in `.claude/skills/` and mirrored to `.agents/skills/`; also packaged
   as the `factory` Claude Code plugin.
6. **Guard hooks** (`tools/docs/hooks/guard.py`): session start prints the board; pre-tool blocks approvals by
   agents, edits to accepted ADRs and the gate log, kit-owned edits outside the kit, `--no-verify`; post-tool runs
   the checker on a changed document.
7. **Checker**: `work-item` type, DOC020 (change kind), DOC016 only warns on drafts.

The constitution text for these changes is in `kit/docs/DOCS_CONSTITUTION.md`, marked *(2.1.0)* in §2, §3, §4, §5,
§6, §7, §8, §9, §14, §16, §21, §23 and §24.

## Alternatives considered

| Option | Why not |
|---|---|
| A single `STATUS.md` ledger for the repository | merge conflicts between parallel sessions; one file per work item merges cleanly |
| Track state in the issue tracker | agents and Codex need it in the repository, versioned with the documents |
| Keep milestone ticks by hand | drifts from the documents; computing them keeps one home per fact |
| Only `AGENTS.md` instructions, no hooks | §1.10: a rule that must never be broken needs an enforcement point |

## Verification

Unit and end-to-end tests in `tools/docs/test_check_docs.py` and `test_factory.py`; `claude plugin validate`; a
trial on one real product before the kit default changes (§17).

## Rollout, migration and rollback

Run `sync_kit.sh` per repository. Existing documents are untouched; work items start with the next change. Rollback:
sync kit 2.0.0; `docs/work/` stays as history.

## Open questions

- Should `review` close automatically from the merged pull request through the GitHub API? (owner: Shadman Arko)
- Which repositories start the trial? (owner: Shadman Arko)

## Decision

<!-- Filled by the approving person with factory.py approve. -->
