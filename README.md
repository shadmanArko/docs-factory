# docs-factory

Skills, tools and guard hooks that walk a person and their coding agent (Claude Code, Codex or any Agent Skills tool)
through the documentation-first factory line of [`DOCS_CONSTITUTION.md`](kit/docs/DOCS_CONSTITUTION.md): from a new
idea to a released, operated feature, one station at a time, with every person's decision kept with a person and
every session handing over to the next.

## How it works

```mermaid
flowchart LR
  I[Intake<br/>WI-NNNN] --> S[Shape<br/>PRFAQ] --> P[Specify<br/>SPEC] --> D[Design<br/>RFC, TM, ARCH, ADR]
  D --> PL[Plan<br/>plan.md, tasks.md] --> B[Build<br/>one task, one PR] --> V[Verify<br/>own context]
  V --> R[Review<br/>people] --> RL[Release] --> O[Operate<br/>RB, SLO] --> L[Learn<br/>PM, RES]
  L -. new work .-> I
```

Three things make it trackable:

| Piece | What it is | Where |
|---|---|---|
| **Work item** | one per change: the need, the triage, the **route** of milestones the change kind and assurance level require (§7), an append-only **gate log** and a **handover log** | `docs/work/WI-NNNN-slug.md` |
| **The board** | every open work item in a few lines: next milestone, who must act (PERSON or agent), the command a person runs, task claims, the last handover. Shown to every Claude Code session at start | `python3 tools/docs/factory.py status --brief` |
| **Gates** | a milestone is done when its documents say so (spec approved, runbook active, tasks checked, released). Gates without a document close by `factory.py pass` (agent, after machine checks) or `factory.py approve` (people only) | the work item's `## Route` |

Example board, from a demo repository:

```text
Docs factory · demo · kit 2.1.0 · 2026-12-21
WI-0001 Approval inbox on the phone · AL2 feature · active · owner Shadman Arko · 1/12 milestones · tasks 0/1
  next: specify (Specify) Spec approved (Definition of Ready for the spec) · PERSON must act · /factory-specify · now: SPEC-0001 draft
  person: SPEC-0001 is a draft: finish it with /factory-specify, then a person reviews it
  claimed: SPEC-0001 T-01 by Rahim/codex
  last handover: 2026-12-21 07:33Z · Shadman Arko with Claude Code claude-opus-5-5 · next: /factory-specify SPEC-0001: answer open question on offline mode
WI-0002 Fix wrong totals in CSV export · AL1 bugfix · proposed · owner Shadman Arko · 0/5 milestones
  next: intake (Intake) Need triaged; the owner decides it is worth doing · PERSON must act · /factory-intake
  person: owner runs: factory.py approve WI-0002
Waiting for a person: ADR-0001 (proposed, owner Shadman Arko)
Checks: 0 error(s), 0 warning(s)
```

## The skills

| Skill (kit / plugin) | Station | The agent does | A person decides |
|---|---|---|---|
| `/factory` · `/factory:next` | all | reads the board and the last handover, says who acts next, runs the right skill | which work item to pick |
| `/factory-intake` · `:intake` | Intake | asks about the need, searches what exists, proposes kind and level, creates the work item | worth doing? confirms kind and level |
| `/factory-shape` · `:shape` | Shape | interviews, drafts the PR/FAQ | accept, reject, park |
| `/factory-specify` · `:specify` | Specify | interviews, drafts EARS requirements, acceptance criteria, quality scenarios | approves the spec (then it is frozen) |
| `/factory-design` · `:design` | Design | RFC, threat model, architecture, assurance case | accepts each |
| `/factory-adr` · `:adr` | Design | one decision in MADR form, or a superseding one | decision makers accept |
| `/factory-plan` · `:plan` | Plan | plan.md with the verification plan, tasks.md, Definition of Ready | plan reviewed |
| `/factory-verify tests` · `:verify` | Build (AL2+) | acceptance tests from the spec in its **own context** | |
| `/factory-build` · `:build` | Build | claims one task, codes against the spec, updates docs in the same PR; bug fixes start with a failing test | |
| `/factory-verify evidence` · `:verify` | Verify | gathers the evidence the level demands, in its own context | |
| `/factory-review` · `:review` | Review | Definition of Done, PR description, reviewers by level, reading guide | reviewers approve and merge |
| `/factory-release` · `:release` | Release | version, changelog, evidence checklist | tags and publishes |
| `/factory-operate` · `:operate` | Operate | SLO and runbooks | on-call owner activates |
| `/factory-learn` · `:learn` | Learn | postmortem, results, quarterly measures | finalises |
| `/factory-ai` · `:ai` | AI components | agent card, evals as the spec, register entry | activates after eval results |
| `/factory-handover` · `:handover` | every session | writes the handover entry; releases claims | |
| `/factory-health` · `:health` | upkeep | checks, overdue reviews, untraced requirements, stale work | re-reviews documents |
| `/factory-init` · `:init` | setup | installs or upgrades the kit in a repository | kit or plugin mode |

Every person's decision is one command the person runs **in their own terminal**, for example
`python3 tools/docs/factory.py approve SPEC-0004`. It fills `approved_by` from their git identity and asks them to
type the ID. It refuses inside an agent session; the guard hooks also block agents from approving, from editing an
accepted ADR or the gate log, from changing kit-owned files, and from `--no-verify`. The merged pull request stays the
approval record, so protect `main` with required reviews.

New to it? Start with the one-page [team cheat sheet](CHEATSHEET.md).

## Install

### Easiest: paste one prompt into Claude Code (one-time, about two minutes)

Open Claude Code in any folder, and paste the prompt below. The link is the real repository, so there is nothing to
edit. Claude Code installs the plugin on your own machine only and guides you if it needs a GitHub sign-in.

```text
Install the docs-factory plugin for me, on this computer only (user scope). Repository:
https://github.com/shadmanArko/docs-factory

Do these steps in order and check each one before the next:
1. Run: claude plugin marketplace add shadmanArko/docs-factory
   If that fails, retry with the full https link above. If GitHub asks for a sign-in, run `gh auth login`
   (install the GitHub CLI first if it is missing) and guide me through it step by step.
2. Run: claude plugin install factory@docs-factory --scope user
3. Run: claude plugin list, and confirm that factory@docs-factory is enabled.
4. Check python3 --version. The factory tools need Python 3.10 or newer. If mine is older, tell me how to
   install a newer one for my system, but do not change anything else.
5. Tell me to type /reload-plugins (or restart Claude Code), then to try /factory:next.

Rules: install only the plugin. Do not edit any project files, do not run any "factory.py approve" command, and
explain any problem in plain words with the exact fix.
```

After that, open Claude Code inside your project and type `/factory:init` once (only if the project does not use
the kit yet), then `/factory:next` at the start of every session.

### Manual commands (the same thing, without the prompt)

**Plugin (one developer, any repository):**

```text
/plugin marketplace add shadmanArko/docs-factory
/plugin install factory@docs-factory
/factory:init
```

**Kit mode (recommended for team repositories):** skills and hooks are copied into the repository, so everyone who
clones it gets the same kit version, including Codex users (`.agents/skills/`).

```sh
python3 path/to/docs-factory/kit/tools/docs/sync_kit.py path/to/your-repo            # or --mode plugin
cd path/to/your-repo && python3 tools/docs/check_docs.py && python3 tools/docs/factory.py status
```

Then open Claude Code in the repository and type `/factory-intake <your idea>`. Requirements: Python 3.10+, git.
Optional: `pre-commit install` for the commit checks.

## A day with it

1. Morning: open Claude Code. The board is already in context. Type `/factory`: it picks up from yesterday's handover.
2. A new idea arrives: `/factory-intake managers want to approve requests from their phone`. Answer four questions;
   run the `approve` command it prints if you want it.
3. `/factory-specify`: answer the interview, correct the requirement table, approve in your terminal.
4. `/factory-plan`, then `/factory-verify tests` (AL2+), then `/factory-build` per task, a colleague or a Codex
   session on another task in parallel: claims keep you apart.
5. Before you stop: `/factory-handover`. Tomorrow, you or anyone else starts from that entry.

## This repository

| Path | What |
|---|---|
| `kit/` | the kit, exactly as copied into every repository: constitution, templates, tools, skills |
| `kit/tools/docs/` | `factory.py` (CLI), `check_docs.py` (checker), `docslib.py`, `sync_kit.py`, `hooks/guard.py`, tests |
| `kit/.claude/skills/` | the 17 skills (source of truth) |
| `plugin/` | the Claude Code plugin, generated from `kit/` by `tools/build_plugin.py` |
| `.claude-plugin/marketplace.json` | makes this repository a plugin marketplace |
| `docs/rfcs/RFC-0001-…` | the proposal for kit 2.1.0 |

## Changing the kit

Edit `kit/`, never `plugin/`. Then:

```sh
python3 -m unittest discover -s kit/tools/docs -p "test_*.py" -q
python3 kit/tools/docs/check_docs.py --root kit --templates
python3 tools/build_plugin.py && claude plugin validate .
```

Bump `kit_version` in `kit/docs/DOCS_CONSTITUTION.md` (§17: a new rule is minor, a rule that fails existing
documents is major), rebuild the plugin, and run `sync_kit.py` against every repository. `sync_kit` only overwrites
files that still carry the `kit-owned: docs-factory` marker and never overwrites repository-specific files.

The constitution here is the 2.0.0 text from `platform-base` with the 2.1.0 changes marked *(2.1.0)*; RFC-0001 is
the proposal for them. If `platform-base` stays your kit repository, copy `kit/` into it (and add a `.kit-source`
file at its root, which tells the guard hook it may edit kit-owned files there); otherwise point §23 at this
repository.
