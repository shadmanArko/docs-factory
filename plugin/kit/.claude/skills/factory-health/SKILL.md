---
name: factory-health
description: Keep documents alive - run all document checks, list overdue reviews, untraced requirements, stale work items, blocked items and broken links, and propose fixes. Use weekly or quarterly, before a release, or when someone asks whether the docs are up to date or healthy.
allowed-tools: Bash(python3 tools/docs/factory.py:*), Bash(python3 tools/docs/check_docs.py:*), Bash(git log:*), Read, Glob, Grep, Edit
---
<!-- kit-owned: docs-factory -->

# Health: documents that stay true

Rules: §15 (keep documents alive), §14 (checks). A wrong document is worse than a missing one.

## Run

```sh
python3 tools/docs/check_docs.py              # structure, IDs, links, approvals
python3 tools/docs/check_docs.py --templates  # templates still valid
python3 tools/docs/check_docs.py --due        # reviews overdue or due within 30 days
python3 tools/docs/check_docs.py --trace      # requirements of approved specs that nothing quotes
python3 tools/docs/factory.py status          # open, blocked and stale work items
```

## Report (one short table, worst first)

| Finding | Document | Owner | Proposed action |
|---|---|---|---|

- **Errors** from the checker: fix them now when they are mechanical (a broken link, a missing index entry); list the
  rest.
- **Overdue reviews**: for each, read the document against the code. If still true, a person re-reviews it
  (`factory.py approve <ID> --status active` bumps `last_reviewed` and `review_by`). If no longer true, propose an
  update or `obsolete`. Never bump dates without reading.
- **Untraced requirements**: name the spec and REQ; propose a test, or ask whether the requirement is obsolete.
- **Stale work items**: no handover entry for 14 days, or `blocked` for 7 days: name the owner and the decision
  waiting.
- **Implemented specs**: a spec whose work item is done and released can move to `implemented` (a person's step).

## Human gate

Status changes are a person's: list the exact `factory.py approve` commands for them to run in their own terminal.
