---
name: factory-design
description: Produce the design documents a change needs after its spec - the RFC for cross-cutting or AL3+ changes, the threat model for AL2+ or a new trust boundary, the architecture description with component assurance levels, and the assurance case at AL3+. Use for the rfc, threat-model or architecture milestones, or when someone asks for a design proposal, threat model or architecture doc.
argument-hint: "[WI-NNNN] [rfc | threat-model | architecture]"
allowed-tools: Bash(python3 tools/docs/factory.py:*), Bash(python3 tools/docs/check_docs.py:*), Read, Glob, Grep, Edit, Write
---
<!-- kit-owned: docs-factory -->

# Design: RFC, threat model, architecture

Station Design (§6). Runs only when the route asks for it: cross-cutting changes, new services, AL2+ (threat model)
and AL3+ (RFC, assurance case). Gate: **accepted by a person; decisions recorded as ADRs**.

## 0. Pick the document

Read the work item's `## Route` (`$ARGUMENTS`). Do the first open design milestone, in this order: threat model
(when the RFC needs its findings) → RFC → architecture. One document per session is fine: hand over between them.
The spec must be approved first; if it is not, stop and say so.

## RFC (`factory.py new rfc "<proposal>" --wi WI-NNNN`)

Checklist: [references/rfc.md](references/rfc.md). In short: lead with the proposal; name the spec and the
requirements it satisfies; one C4 view of at most ~15 boxes; contracts and data with breaking-change notes (§11);
security and tenancy by linking the threat model; at least two alternatives with why not; at AL3+ the critical
properties, their plain-language statement and the planned model check or proof (§19); rollout and rollback.

Each significant decision the RFC settles becomes an ADR: run `/factory-adr` for each and link them. Set
`status: discussion` when it is ready for comments.

## Threat model (`factory.py new threat-model "<scope>" --wi WI-NNNN`)

Checklist: [references/threat-model.md](references/threat-model.md). Answer the four questions. Use STRIDE for each
element crossing a trust boundary; LINDDUN where personal data flows; OWASP Top 10 for LLM and for Agentic
Applications plus MITRE ATLAS when AI is involved; STPA or FMEA where people can be harmed. Every mitigation becomes
a requirement in the spec (propose the spec change to the person; an approved spec changes only through review) or
links an existing REQ. Never write unfixed weaknesses or detection rules here (§13): tell the person to keep those
in a private channel.

If the repository already has an active threat model that covers the component, update it instead of creating one,
and link it to the work item: `factory.py link WI-NNNN TM-NNNN`.

## Architecture (`factory.py new architecture "<system>" --wi WI-NNNN`)

arc42 with C4 views. The building-block table sets the **assurance level of every component**; changing a level
needs an ADR (§7). From AL3 fill `## 12. Assurance case`: claims `CL-NN`, argument, evidence links, approved proof
assumptions (§19). Update the existing description when there is one, rather than adding another.

## Self-check for every design document

- [ ] It cites the spec's REQ and QS IDs instead of restating them.
- [ ] Diagrams are Mermaid, about 15 boxes at most.
- [ ] No secrets, hostnames, IP addresses or personal data (§10).
- [ ] `python3 tools/docs/check_docs.py --files <file>` is clean; guidance comments and marker removed.

## Human gate

Show the person the decision summary (proposal, alternatives, top threats and mitigations) and ask for review. Then:

> In your own terminal: `python3 tools/docs/factory.py approve RFC-NNNN` (or `TM-NNNN`, `ARCH-NNNN`).
> At AL3 two people approve, at least one who took no part in the work (§8): the second reviewer approves the pull
> request.

## Finish

`/factory-handover` naming the document, its status, the ADRs still proposed, and the next design milestone or
`/factory-plan`.
