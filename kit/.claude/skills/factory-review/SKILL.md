---
name: factory-review
description: Prepare a change for human review - check the Definition of Done, write or fix the pull request description with requirements and evidence, name the reviewers the assurance level requires, and give reviewers a short guided reading. Use for the review milestone, before asking anyone to approve or merge a pull request.
argument-hint: "[WI-NNNN | PR number]"
allowed-tools: Bash(python3 tools/docs/factory.py:*), Bash(python3 tools/docs/check_docs.py:*), Bash(git diff:*), Bash(git log:*), Bash(gh pr view:*), Bash(gh pr diff:*), Bash(gh pr edit:*), Read, Glob, Grep, Edit
---
<!-- kit-owned: docs-factory -->

# Review: ready for people

Station Review (§6). Output: a pull request that a person can approve in minutes. Gate: **approved by people with
the independence the level requires, and merged** (§8). You prepare; you never approve or merge.

## Steps

1. **Definition of Done, machine part**: `python3 tools/docs/factory.py dod SPEC-NNNN` for each spec in scope. Fix
   what you can (traceability table, changelog line, document checks); report what you cannot.
2. **The verify milestone is passed** (see `factory.py route WI-NNNN`). If not, stop: `/factory-verify evidence`.
3. **Pull request description** (template `.github/pull_request_template.md`): what and why in two sentences; the
   work item, spec, task and level; a table of every requirement in scope with its evidence link; the checklist
   ticked only where true; the agent-run section (agent, model, prompt version, task, tools, cost if known, §9.11).
   With `gh` available, update it with `gh pr edit`; otherwise give the text to the person.
4. **Reviewers by level** (§8):

| Level | Reviewers |
|---|---|
| AL0, AL1 | one person |
| AL2 | one person who is not the author |
| AL3 | two people, at least one who took no part in the work |
| AL4 | as the domain standard requires |

   An agent-authored change still needs a person who can explain every line (§9.14). Suggest `CODEOWNERS` entries
   when the team grows (§15).
5. **Reading guide for the reviewer** (in the PR or as a comment, at most ten lines): where to start, the risky
   parts, what the tests do not cover, any assumption a proof relies on, and the documents changed. Point to IDs.

## Human gate

> Reviewers approve on the pull request and a person merges it. The merged pull request is the approval record (§8).
> After the merge, the owner closes the gate in their own terminal:
> `python3 tools/docs/factory.py approve WI-NNNN --milestone review --note "PR #<n> merged"`

## Finish

`/factory-handover` with the PR link, reviewers requested, and anything they must look at closely.
