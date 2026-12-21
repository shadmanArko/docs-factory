<!-- kit-owned: docs-factory -->
# RFC checklist

A good RFC (Google design docs, HashiCorp RFC template) lets a reviewer decide in 15 minutes.

- **Summary first**: three sentences that a reviewer could approve on their own.
- **Goals and non-goals**: non-goals stop scope creep in review.
- **Requirements served**: `REQ-NNNN-NN` IDs, not their text.
- **The design**: data flow, components, contracts. Prefer the smallest change that meets the spec.
- **Contracts**: every API (OpenAPI), event (JSON Schema) and data product (ODCS) touched; breaking changes need a new
  major version and a deprecation path (§11).
- **Data**: migrations, backfills, retention, personal data classes.
- **Security and tenancy**: link `TM-NNNN`; state which threats this design mitigates.
- **Alternatives**: at least two, including "do nothing", each with why not.
- **Verification of the design** (AL3+): the critical properties in plain language, then the formal statement a
  person will approve, and the tool rung (§19 ladder: types → static analysis → property tests → model check of the
  design → bounded model check of code → proof → verified components). Climb only as high as the risk needs.
- **Rollout and rollback**: flags, staged rollout, how to undo, what to watch.
- **Cost**: build effort, run cost, token cost for AI parts.
- **Open questions**: each with an owner and a date.

Decisions that outlive the RFC (a technology, a pattern, a boundary) each get an ADR.
