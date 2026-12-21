---
name: factory-release
description: Prepare a release - move Unreleased changelog entries into a version section by Semantic Versioning, and assemble the release evidence the assurance level demands (SBOM, provenance level, signatures, test, eval and proof reports, known issues). Use for the release milestone or when someone wants to cut, tag or ship a version.
argument-hint: "[version | WI-NNNN]"
allowed-tools: Bash(python3 tools/docs/factory.py:*), Bash(python3 tools/docs/check_docs.py:*), Bash(git log:*), Bash(git tag --list:*), Bash(git describe:*), Read, Glob, Grep, Edit
---
<!-- kit-owned: docs-factory -->

# Release: version, changelog, evidence

Station Release (§6, §12). Output: a version section in `CHANGELOG.md` and the evidence stored with the release.
Gate: **the release gate of the level passes; a person tags and publishes.**

## Steps

1. **What is in it**: `git log <last tag>..HEAD --oneline` and the `## [Unreleased]` section. Every entry quotes IDs;
   every merged work item on this release has a line. Entries are written for people, not commit messages.
2. **Version** by Semantic Versioning: a breaking change (removed or renamed field, changed contract) is a major
   version; a new feature is minor; fixes are patch. Contracts follow the same rule (§11). Propose the number with
   the reason; the person confirms.
3. **Changelog**: rename `[Unreleased]` content into `## [x.y.z] - YYYY-MM-DD` with `Added`, `Changed`, `Deprecated`,
   `Removed`, `Fixed`, `Security`, and start a fresh empty `[Unreleased]`. Drop empty headings.
4. **Evidence checklist** by level (§12); for each item say where it is produced (CI job, artifact name):

| Evidence | AL1 | AL2 | AL3 | AL4 |
|---|---|---|---|---|
| Changelog entry and version | yes | yes | yes | yes |
| SBOM (CycloneDX or SPDX), AI/ML BOM for AI components | yes | yes | yes | yes |
| Build provenance (SLSA Build track) | L1 | L2 | L3 | L3 |
| Signed artefacts and provenance in a transparency log | optional | yes | yes | yes |
| Test, mutation, fuzzing and eval reports | tests, evals | all that apply | all that apply | all that apply |
| Model-check and proof results with assumptions | no | no | yes | yes |
| Updated assurance case | no | no | yes | yes |
| Known open issues and security-update commitment | yes | yes | yes | yes |

   A missing item blocks the release; say which pipeline step would produce it.
5. **Operate is ready**: at AL2+ the runbook and SLO exist and are active before customers use it (§6). If not, run
   `/factory-operate` first.

## Human gate

> A person tags and publishes the release (`git tag -s vX.Y.Z`, then the release pipeline), after artefacts are
> verified (signature and provenance) before deploy. The `release` milestone closes by itself once the work item's
> spec or ID appears in a released changelog section.

## Finish

`/factory-handover` with the version, the evidence links, and anything still missing.
