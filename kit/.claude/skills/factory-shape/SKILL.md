---
name: factory-shape
description: Write the PR/FAQ for a new capability (why we build it, the customer promise, how success is measured) with the person, before any spec. Use when a work item's route starts with the shape milestone or someone asks for a PR/FAQ or product pitch.
argument-hint: "[WI-NNNN]"
allowed-tools: Bash(python3 tools/docs/factory.py:*), Bash(python3 tools/docs/check_docs.py:*), Read, Glob, Grep, Edit, Write
---
<!-- kit-owned: docs-factory -->

# Shape: the PR/FAQ

Station Shape (§6). Output: `docs/product/PRFAQ-NNNN-slug.md`, at most two pages. Gate: **accepted by the owner**.

## Steps

1. **Load only what you need**: the work item (`$ARGUMENTS`, or ask which), its `## Need` and `## Triage`, and its
   newest handover entry. Nothing else yet.
2. **Interview the person** (one round, at most four questions; skip what the work item already answers):
   - Who exactly is the customer, and what do they do today instead?
   - What is the one sentence they would tell a colleague after using it?
   - Which number would show it worked (today's value and the target)?
   - What is the riskiest assumption, and the cheapest way to test it?
3. **Create the document**:
   `python3 tools/docs/factory.py new prfaq "<customer-facing headline>" --wi WI-NNNN`
4. **Draft it** in the template's order. Rules: write as if it shipped today; customer words, no technical design;
   every measure has today's value, a target and how it is measured; the internal FAQ answers "why now", "riskiest
   assumption", "expected assurance level" and "cost to build and run". Mark invented quotes as illustrative.
   Delete guidance comments and the marker line.
5. **Self-check** before you show it: fits on two pages; a customer would understand the headline; nothing says
   *how*; every claim about the customer is marked as known or assumed. Run
   `python3 tools/docs/check_docs.py --files <file>`.
6. **Move it to review** (agents may): set `status: in-review`. Show the person the headline, the measures and the
   riskiest assumption, and ask for corrections. Apply them.

## Human gate

> PRFAQ-NNNN is in review. If you accept it, in your own terminal:
> `python3 tools/docs/factory.py approve PRFAQ-NNNN` (or `--status rejected` / `--status parked`).

A rejected or parked PR/FAQ ends the route here: the owner sets the work item to `dropped` or keeps it `blocked`.

## Finish

`/factory-handover` with "Next: owner decides PRFAQ-NNNN; then /factory-specify".
