---
name: factory-handover
description: Write a short handover entry into the work item before a session ends or work changes hands - what was done, the exact next step, what blocks it, open questions, files touched, and which person or agent did it - so the next person or LLM continues without re-reading everything. Use at the end of every working session, when switching tasks, or when someone says hand over, wrap up, pause or stop for today.
argument-hint: "[WI-NNNN]"
allowed-tools: Bash(python3 tools/docs/factory.py:*), Bash(python3 tools/docs/check_docs.py:*), Bash(git status:*), Bash(git diff --stat:*), Bash(git log:*), Read
---
<!-- kit-owned: docs-factory -->

# Handover: leave the work ready for the next person or agent

Every session ends with a handover entry in the work item (§21.9: small handovers, progress in files, not in the
conversation). The next session, human or agent, Claude Code or Codex, reads only this entry and the board.

## Steps

1. **Which work item**: `$ARGUMENTS`, or the one this session worked on. If the session touched several, write one
   entry per work item.
2. **Collect facts, not memories**: `git status --short`, `git diff --stat`, `git log --oneline -5`, and
   `python3 tools/docs/factory.py route WI-NNNN`. Note uncommitted changes: commit them or say they are uncommitted.
3. **Write the entry** (each field one or two lines; quote IDs, never paste document text):
   - **Did**: what changed, with IDs (`Drafted REQ-0004-01..07; SPEC-0004 in-review`).
   - **Next**: the single next action and its skill, specific enough to start without asking
     (`/factory-build SPEC-0004 T-03: expiry rule; tests in tests/test_expiry.py are red as expected`).
   - **Blocked**: who or what is waited on, or `none`. A person's decision is a block: name the person and the
     command they run.
   - **Files**: the main files touched, if not obvious from Did.
   - **Open questions**: with an owner.
4. **Record it**:

```sh
python3 tools/docs/factory.py handover WI-NNNN \
  --did "..." --next "..." --blocked "none" \
  --agent "<agent and model, e.g. Claude Code claude-opus-5-5>" --session "${CLAUDE_SESSION_ID}" \
  [--files "..."] [--decisions "..."]
```

   In tools that do not fill `${CLAUDE_SESSION_ID}`, leave `--session` out. A real block sets the work item to
   `blocked`; only a person sets it active again.
5. **Release what you hold**: a task you claimed but did not finish stays claimed only if you will continue it;
   otherwise `python3 tools/docs/factory.py unclaim SPEC-NNNN T-NN`.
6. **Commit** the work item with the rest of the session's work (`Hand over WI-NNNN: <next step>`), and push, so the
   next person sees it. Never `--no-verify`.
7. Tell the person, in two lines: what is done and what happens next (and who must act).
