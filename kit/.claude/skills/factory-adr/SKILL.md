---
name: factory-adr
description: Record one architecture decision as an ADR (MADR 4.0) - context, options, the decision and its consequences - or supersede an earlier one. Use when a significant technical choice is made or needed (a technology, a pattern, a boundary, an assurance level change), for the decisions milestone, or when someone says "let's decide" or "why did we choose".
argument-hint: "[WI-NNNN] [decision in plain words]"
allowed-tools: Bash(python3 tools/docs/factory.py:*), Bash(python3 tools/docs/check_docs.py:*), Read, Glob, Grep, Edit, Write
---
<!-- kit-owned: docs-factory -->

# Decide: one ADR

Station Design (§6, decisions). Output: `docs/adr/ADR-NNNN-slug.md`, at most two pages, MADR 4.0. Gate: **the
decision makers accept or reject it** (people).

## When an ADR is needed

A decision is significant when it is hard to undo, affects more than one component, changes a contract or a
component's assurance level, adopts a technology (§17), or someone will later ask "why". A choice inside one
function is not an ADR.

## Steps

1. **Search first**: `grep -ril "<topic>" docs/adr`. If an accepted ADR already decides this, either follow it or
   write a new ADR that **supersedes** it. Never edit an accepted ADR: the hooks block it (§8).
2. **Ask the person** (one round): which options are on the table, what matters most (the drivers), who decides,
   who must be consulted or informed.
3. **Create**: `python3 tools/docs/factory.py new adr "<decision as a sentence>" --wi WI-NNNN`
   The title states the decision taken, for example "Use events instead of synchronous calls between billing and
   ledger".
4. **Draft**: context in two to four sentences linking the spec or RFC; drivers as REQ/QS IDs and constraints; at
   least two real options with pros and cons; the outcome naming the drivers it satisfies; consequences good and
   bad; **confirmation**: how we will know it is followed (a test, an architecture rule, a review item). Fill
   `consulted` and `informed`; leave `decision_makers` and `approved_on` empty for the people. Delete guidance and
   marker; check the file.
5. **Superseding**: put the old ID in `supersedes:` of the new ADR. The old one is marked superseded by a person.

## Human gate

> ADR-NNNN is proposed. The decision makers accept it in their own terminal:
> `python3 tools/docs/factory.py approve ADR-NNNN --decision-makers "Name One, Name Two"`
> (or `--status rejected`). To retire the old decision:
> `python3 tools/docs/factory.py approve ADR-OLD --status superseded --superseded-by ADR-NNNN`

If the work item's `decisions` milestone has no ADR because nothing significant was decided, the owner confirms
that instead: `python3 tools/docs/factory.py approve WI-NNNN --milestone decisions --note "no significant decision"`.

## Finish

`/factory-handover` listing the ADR, its status and who must decide.
