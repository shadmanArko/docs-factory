# Changelog

All notable changes to the docs-factory kit, in the [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) format.
Versions follow [Semantic Versioning](https://semver.org/) and equal `kit_version` in the constitution.

## [Unreleased]

## [2.1.0] - 2026-12-21

### Added

- Work item document type (`WI-NNNN`, `docs/work/`) with route, gate log and handover log (RFC-0001).
- `tools/docs/factory.py`: board, intake, routes, new documents from templates, task claims, Definition of Ready and
  Done checks, agent gates, handovers, and people-only approvals.
- 17 Agent Skills, one per station plus conductor, handover, health and init, in `.claude/skills/` and
  `.agents/skills/`; the same skills as the `factory` Claude Code plugin.
- Guard hooks: board at session start; agents blocked from approving, editing accepted ADRs, the gate log or
  kit-owned files, and skipping commit checks; documents checked after each agent edit.
- Templates for every document type, repository starter files, folder indexes, CI workflow and pre-commit config.
- `check_docs.py` with `--templates`, `--due`, `--trace`, `--files`, and tests.

### Changed

- DOC016 only warns while a document is a draft.
