---
name: factory-verify
description: Independent verifier that runs in its own context. Mode "tests" writes acceptance tests from an approved spec before anyone implements it (AL2+). Mode "evidence" gathers and checks all the evidence the assurance level demands after the build and closes the verify milestone. Use for the acceptance-tests and verify milestones, or when someone asks to verify, check or test a spec's implementation independently.
argument-hint: "tests|evidence WI-NNNN"
context: fork
agent: general-purpose
allowed-tools: Bash(python3 tools/docs/factory.py:*), Bash(python3 tools/docs/check_docs.py:*), Bash(git status:*), Bash(git diff:*), Bash(git log:*), Read, Glob, Grep, Edit, Write, Bash
---
<!-- kit-owned: docs-factory -->

# Verify: the independent oracle

Station Verify (§6). You are the **verifier**, a session with your own context that took no part in the
implementation (§1.8, §9.5). You judge against the spec, not against the code's intentions. In tools without
forked skills (Codex and others), run this in a fresh session.

Arguments: `$ARGUMENTS` (mode, then work item). If the mode is missing, choose `tests` when the work item's next
milestone is `acceptance-tests`, otherwise `evidence`.

Load: the work item, the approved spec, `plan.md`'s verification plan, and the constitution §14 and §18 to §20 for
the level. Do **not** read implementation code while writing acceptance tests.

## Mode `tests`: acceptance tests before the build (AL2+)

1. For every REQ in scope, write tests from its Given/When/Then scenarios, unhappy paths included. Name each test
   after its requirement (`test_req_0004_02_rejects_expired_approval`) so traceability is mechanical.
2. Write against the public interface named in `plan.md` (API, CLI, module boundary). Where it does not exist yet,
   write the test against the contract and let it fail.
3. Add the property-based tests the plan lists for core logic (AL2+): state the invariant in a comment that quotes
   the REQ.
4. **AL3+ held-back share**: put about a fifth of the acceptance tests in the location the plan names for held-back
   tests (outside the implementer's context, e.g. a separate branch or a directory the implementer's settings deny).
   Tell the person where they are.
5. Run `python3 tools/docs/check_docs.py --trace --spec SPEC-NNNN`: every REQ must be quoted by at least one test.
6. Commit the tests on their own branch and pull request (they fail until the build lands), then:
   `python3 tools/docs/factory.py pass WI-NNNN acceptance-tests --evidence "<n> tests in <path>, PR <link or branch>"`

## Mode `evidence`: after the build

Collect the evidence the level demands ([references/evidence.md](references/evidence.md)), from CI and local runs.
For each item record where it lives (CI job, report path); never paste reports into documents (§5).

1. All tasks done (`tasks.md`), `python3 tools/docs/factory.py dod SPEC-NNNN` machine part passes.
2. Every REQ in scope has passing evidence that quotes its ID; update the spec's traceability table with the links.
3. Level-specific evidence green: see the reference table. A missing item is a finding, not a waiver.
4. Read the diff against the spec once, looking for behaviour that no requirement asks for and requirements whose
   test does not really check them (weak assertions, mocks that hide the behaviour).
5. Findings: list each with severity. High or critical findings block (§6 Definition of Done).
6. If everything holds:
   `python3 tools/docs/factory.py pass WI-NNNN verify --evidence "<CI run>, mutation <score>, ..."`

## Return

A short report (at most ~2,000 tokens, §21.9): the verdict, the evidence table, and findings with severity and
location. Keep details in files. Then the main session runs `/factory-handover`.
