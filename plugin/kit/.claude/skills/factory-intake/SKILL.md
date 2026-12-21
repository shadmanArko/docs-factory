---
name: factory-intake
description: Turn a new idea, requirement, feature request, bug, incident or technology proposal into a triaged work item with an owner, a change kind, an assurance level and a route of milestones. Use whenever new work arrives that has no work item yet.
argument-hint: "[the need in plain words]"
allowed-tools: Bash(python3 tools/docs/factory.py:*), Bash(python3 tools/docs/check_docs.py:*), Bash(git log:*), Bash(git grep:*), Read, Glob, Grep, Edit
---
<!-- kit-owned: docs-factory -->

# Intake: triage a need into a work item

Station Intake (§6). Output: `docs/work/WI-NNNN-slug.md`, a triaged need with an owner. Gate: **the owner decides
it is worth doing** (a person).

## 1. Understand the need

The need: `$ARGUMENTS`. If it is vague, ask the person (AskUserQuestion in Claude Code; plain questions elsewhere),
one round, at most four questions:

- Who has the problem, and what hurts today?
- What would "better" look like, in a measurable way if possible?
- What is the worst thing that could happen if this goes wrong? (This sets the assurance level.)
- Is anything already decided: deadline, constraint, a technology?

## 2. Search before you create (§9.2)

Search `docs/` and the code for what already exists: open work items, specs, ADRs, components with similar names
(`grep -ri`, `git log --oneline -S`). If an existing work item or spec already covers it, say so and propose to
extend that one instead of opening a new one.

## 3. Classify (propose; the person confirms)

**Change kind** (§7 change table):

| Kind | When |
|---|---|
| `spike` | AL0 exploration, never deployed; promoting it means a new intake |
| `bugfix` | bug fix, small refactor, dependency update |
| `feature` | a feature inside one repository |
| `cross-cutting` | crosses repositories, or changes a contract, data model, security or tenancy |
| `new-service` | a new service, product or department |
| `ai-component` | a new or changed production AI model or agent |
| `tech-adoption` | a new language, framework, agent, model or verification tool |
| `incident` | a customer-visible incident |
| `milestone` | a finished milestone that needs a results doc |

**Assurance level** by the consequence of a failure, never by the size of the work (§7): AL0 nothing outside the
team; AL1 inconvenience, easy to undo; AL2 money, personal data, customer trust, service levels; AL3 irreversible
loss, security or isolation breach, legal exposure; AL4 harm to people or certification. The change takes the
highest level of any component it touches (check `docs/architecture/`).

**New capability?** If customers get something they could not do before, add `--new-capability`: the route then
starts with a PR/FAQ (Shape).

Show the person your proposal in three lines (kind, level, new capability: yes/no, each with a one-line reason)
and ask them to confirm or correct it. This is the person's decision; do not proceed on a guess.

## 4. Create the work item

```sh
python3 tools/docs/factory.py intake "<short title>" --kind <kind> --al <ALn> [--new-capability] --need "<2-5 sentences>"
```

Then fill `## Triage` in the new file (one line each: what you searched and found, why this kind, why this level,
components, out of scope). Delete the template's guidance comments and marker line. Run
`python3 tools/docs/check_docs.py --files <the file>` until it is clean.

## 5. Human gate

Tell the person:

> WI-NNNN is drafted with route: <the route>. You own the decision that it is worth doing. In your own terminal:
> `python3 tools/docs/factory.py approve WI-NNNN`

Do not approve it yourself (§8). A `bugfix` or `incident` may be urgent: say that the person can approve right away
and you can start on the failing test.

## 6. Finish

Run `/factory-handover` with what you created and "Next: owner approves WI-NNNN, then <first station skill>".
Suggest one commit: `Add WI-NNNN: <title>`.
