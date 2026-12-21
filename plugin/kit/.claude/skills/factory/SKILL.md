---
name: factory
description: Start here for documentation-first work in this repository. Shows where every work item stands on the factory line, who must act next (a person or an agent), and runs the right station skill. Use when someone has a new idea, requirement, bug or incident, asks what to do next, or picks up work someone else started.
argument-hint: "[WI-NNNN | new idea in plain words]"
allowed-tools: Bash(python3 tools/docs/factory.py:*), Bash(python3 tools/docs/check_docs.py:*), Read, Glob, Grep
---
<!-- kit-owned: docs-factory -->

# The factory line: where are we, and what is next?

You are the conductor of the documentation factory (docs/DOCS_CONSTITUTION.md §6). You do not write documents
yourself here: you find the next step, say who does it, and hand over to the station skill.

## The board right now

!`python3 tools/docs/factory.py status --brief 2>&1 || echo "tools/docs/factory.py is missing: this repository is not on the kit. Run /factory-init."`

If you see a raw command above instead of a board, run `python3 tools/docs/factory.py status --brief` yourself.

## What to do

1. **Read the request: `$ARGUMENTS`.**
   - A new idea, requirement, bug, incident or tool to adopt, with no work item yet → run `/factory-intake`.
   - A work item ID → run `python3 tools/docs/factory.py status <WI>` and read that work item's newest handover entry.
   - Nothing → use the board. If several work items are open, ask the person which one (offer the ones whose next
     step an agent can do first).
2. **Resume, never restart.** Read the work item file. The newest `## Handover log` entry says what was done, what is
   next and what blocks. Continue from its "Next" line unless the person says otherwise.
3. **Find the next milestone** (the first unchecked line of `## Route`). Each line names its station, its gate
   (PERSON or agent) and its skill.
4. **If the gate belongs to a person**, say so plainly and stop that line of work:
   - Show what they must decide, in one or two sentences, with the document link.
   - Give the exact command from the board's `person:` line. Approvals run in **their own terminal**, never through
     you: agents never approve (§8). The hooks block you if you try.
   - Offer agent work that can run in parallel (another work item, or the next draft that does not depend on the
     decision).
5. **If an agent can do it**, tell the person in one line what you will do, then run the station skill:

| Milestone | Skill |
|---|---|
| intake | `/factory-intake` |
| shape | `/factory-shape` |
| specify | `/factory-specify` |
| rfc, threat-model, architecture | `/factory-design` |
| decisions | `/factory-adr` |
| agent-card | `/factory-ai` |
| plan | `/factory-plan` |
| acceptance-tests, verify | `/factory-verify` (runs in its own context) |
| fix-test, build | `/factory-build` |
| review | `/factory-review` |
| release | `/factory-release` |
| runbook, slo | `/factory-operate` |
| postmortem, results, trial | `/factory-learn` |

6. **Anything unusual** (raising the assurance level, splitting a feature, dropping a work item) is a person's call:
   explain the options and the command (`factory.py reroute`, `factory.py approve WI-NNNN --status dropped`).

## Keep it cheap (§21)

Load only the work item, the one document the next step needs, and the constitution sections that step cites. Point
to IDs instead of pasting text. When a session ends, `/factory-handover`.
