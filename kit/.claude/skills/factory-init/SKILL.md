---
name: factory-init
description: Put a repository on the documentation factory, or upgrade it to a newer kit - copies the constitution, templates, checker, factory tools, skills and guard hooks, creates AGENTS.md, CLAUDE.md, CHANGELOG.md and the docs folders, records the adoption profile, and checks everything. Use once per new project, or when the kit version changes.
argument-hint: "[path to the docs-factory kit] [--mode kit|plugin]"
disable-model-invocation: true
allowed-tools: Bash(python3:*), Bash(git status:*), Bash(git init:*), Bash(git add:*), Bash(git switch:*), Bash(ls:*), Read, Glob, Grep, Edit
---
<!-- kit-owned: docs-factory -->

# Init: put this repository on the factory line

Rules: §16 (the kit), §17 (changing it), §23 (adoption profile).

## 1. Find the kit

In order, use the first that exists:

1. The path in `$ARGUMENTS`.
2. The plugin's bundled kit: `${CLAUDE_SKILL_DIR}/../../kit` (when this skill comes from the docs-factory plugin).
3. This repository's own kit (upgrade): `tools/docs/sync_kit.py` already present, and the person gives the path of a
   newer kit.

If none, ask the person for the path to their docs-factory clone (or the kit repository). The kit is the folder
that contains `tools/docs/sync_kit.py` and `docs/templates/`.

## 2. Decide the mode with the person

- **kit** (recommended for team repositories): skills, hooks and tools are copied into the repository and versioned
  with it; everyone who clones gets the same kit version; the plugin is disabled for this project.
- **plugin**: only documents, templates and tools are copied; skills and hooks come from each developer's installed
  docs-factory plugin.

## 3. Preview, then copy

```sh
python3 <kit>/tools/docs/sync_kit.py . --mode <mode> --dry-run
python3 <kit>/tools/docs/sync_kit.py . --mode <mode>
```

Show the person the list. A `skip` line means a local change to a kit-owned file: never overwrite it silently; show
the diff and ask. Not a git repository yet: ask, then `git init` and create a branch `docs/factory-init`.

## 4. Fill the repository-specific files (ask, one round)

- AGENTS.md: what the repository is (two sentences), its build, test and lint commands, its highest assurance level.
- Adoption profile (§23 of the constitution, kept in the kit repository): kit repository, workspace repository,
  contracts repository. If this repository is new to the factory, tell the person which §23 rows the kit maintainer
  should add; do not edit the constitution here (it is kit-owned).
- SECURITY.md: the reporting contact.
- If the repository already has a `CLAUDE.md`, make sure it imports `@AGENTS.md` instead of overwriting it.

## 5. Check

```sh
python3 tools/docs/check_docs.py
python3 tools/docs/check_docs.py --templates
python3 -m unittest discover -s tools/docs -p "test_*.py" -q
python3 tools/docs/factory.py status
```

All green, or explain each finding. Recommend: `pre-commit install`; branch protection on `main` requiring the
`docs` workflow and at least one approving review (the real approval record, §8); `CODEOWNERS` for `docs/` once the
team grows.

## 6. Finish

Suggest one commit: `Adopt docs-factory kit <version>`. Then: "Start your first piece of work with `/factory-intake`
(or `/factory:intake` with the plugin)." Restart the session so the new skills and hooks load.
