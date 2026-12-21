<!-- kit-owned: docs-factory template; delete this line and the guidance comments when you fill the document -->

# Plan for SPEC-NNNN: {{TITLE}}

<!-- How we will build what spec.md asks for. Belongs to spec.md (no front matter). Reviewed with the spec before
     Build (§6). Short: link to RFCs and ADRs instead of repeating them. -->

## Approach

<!-- The shape of the solution in a few paragraphs. Name the ADRs for each significant decision. -->

## Contracts

<!-- Every API, event schema or data contract this touches, and whether the change is breaking (§11).
     Write "none" when there are none. -->

## Data and migrations

<!-- Schema changes, backfills, how old and new versions coexist. "none" when there are none. -->

## Verification plan

<!-- The evidence each requirement's verification method will produce (§18). The assurance level decides the rows:
     AL2+ adds property-based tests, a mutation floor, fuzzing of outside input; AL3+ adds model checks or proofs. -->

| Requirement | Method | Evidence (test name, proof file, eval case, report) | Written by |
|---|---|---|---|
| REQ-NNNN-01: <short name> | test | `test_req_NNNN_01_<behaviour>` | verifier session |

## Rollout and rollback

<!-- Feature flags, staged rollout, how to undo it, what to watch. At AL2+ name the runbook and SLO. -->

## Risks

<!-- What could go wrong in the build itself, and what we do about it. -->
