<!-- kit-owned: docs-factory -->
# Evidence by assurance level (§7, §12, §14, §18 to §20)

| Evidence | AL1 | AL2 | AL3 | AL4 |
|---|---|---|---|---|
| Lint, types, unit tests | yes | yes | yes | yes |
| Integration and contract tests | yes | yes | yes | yes |
| Every REQ quoted by passing evidence (`check_docs.py --trace --strict`) | review | gate | gate | gate |
| Coverage of changed code | reported | floor | floor, branches | as the standard (e.g. MC/DC) |
| Mutation score on changed code | no | floor | higher floor | as the standard |
| Property-based tests for core logic | no | yes | yes | yes |
| Fuzzing of outside input | no | on change | continuous | continuous |
| Model check or proof of critical properties, assumptions listed and approved | no | no | yes | yes |
| Deterministic simulation for concurrency | no | no | yes | as the standard |
| Held-back acceptance tests run by the verifier | no | no | yes | yes |
| Static analysis, dependency and secret scans | yes | yes | yes | yes |
| ASVS level | 1 | 2 | 3 | 3 |
| AI components: regression evals | yes | yes | yes | yes |
| AI components: safety and security evals, red-team pass before launch | no | yes | yes | yes |
| Independent security review | no | no | yes | yes |

Floors are numbers each repository sets in its configuration and only ever raises.

## Checks that catch weak tests

- A test that passes with the behaviour removed proves nothing: mutation testing finds these.
- Mocks of outside services must be contract-tested against the real behaviour (§18).
- Flaky tests are quarantined with an owner and a date, never retried away.
- Test data is synthetic or anonymised.

## Proofs

A proof shows the code matches its statement, not that the statement is right. Check that every formal statement
has a plain-language twin approved by a named person, and that the assumption list (axioms, `sorry`, `admit`,
`assume`, unverified libraries, compiler, hardware) is complete and approved (§19). An agent never weakens a statement
or adds an assumption to make a proof pass.
