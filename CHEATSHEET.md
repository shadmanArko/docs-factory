# Docs Factory: team cheat sheet

Write the documents first, build later. **Claude drafts, people decide.** Everything lives in git, next to the code.

| Claude does | You do |
|---|---|
| Drafts the documents, asks questions, writes code and tests, keeps the board up to date | Read the drafts, answer questions, and **approve** each gate in your own terminal |

## 1. One-time setup (each teammate)

Open Claude Code in any folder and paste this prompt. The link is the real repository, so there is nothing to edit.
Claude Code installs the plugin on your computer only, and guides you if it needs a GitHub sign-in.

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

Then:

1. Restart Claude Code (or type `/reload-plugins`) and try `/factory:next`. That is the whole setup.
2. Get your project: `git clone <project-repo-url>`, `cd <project>`, `claude`.
3. **First time in a project only** (the project does not use the kit yet): type `/factory:init`, then commit the
   result. Teammates who clone later get it from git and skip this step.

Needs Git, Claude Code and Python 3.10 or newer. On a Mac the default `python3` can be 3.9; the prompt checks this.

## 2. The line every feature follows

```mermaid
flowchart LR
  A["1 Intake<br/>idea to work item"]:::you --> B["2 Specify<br/>WHAT it must do"]:::you
  B --> C["3 Decide<br/>big choices (ADR)"]:::you
  C --> D["4 Plan<br/>HOW + task list"]:::you
  D --> E["5 Build<br/>code + tests"]:::ai
  E --> F["6 Verify<br/>independent check"]:::ai
  F --> G["7 Review<br/>people approve"]:::you
  G --> H["8 Release<br/>version + tag"]:::you
  classDef you fill:#ffe9dc,stroke:#d9480f,color:#1f2328;
  classDef ai fill:#dff3ea,stroke:#0b6e4f,color:#1f2328;
```

Orange: a person approves the gate, in their own terminal. Green: Claude does the work and the board shows it.
**Stop after step 4 for features you will build later.** The board remembers.

## 3. Where things live (in the repository)

```text
my-service/
  docs/
    work/    WI-0001-refunds.md        one work item per feature
             WI-0002-invoices.md
    specs/   SPEC-0001-refunds/
               spec.md                 WHAT (requirements, REQ-0001-01, ...)
               plan.md                 HOW
               tasks.md                small steps, one pull request each
    adr/     big decisions
    rfcs/    cross-service changes
  src/  tests/
```

One feature = one work item + one spec folder. Different features are different files, so teammates rarely collide.

## 4. Your daily routine

1. **Start:** open the project in Claude Code and type `/factory` (or `/factory:next`). It shows every feature, where
   it stands, and who acts next.
2. **Work:** follow the one next step it names. Answer Claude's questions and read what it drafts.
3. **Approve** (only when it says a person must), in your **normal terminal**, not in Claude Code:

   ```sh
   python3 tools/docs/factory.py approve WI-0001
   ```

   Type the ID again at the prompt to confirm. Then tell Claude, and it commits.
4. **Stop:** type `/factory-handover` so the next person or session continues without re-reading everything.

## 5. Starting a new feature, example: "refunds"

| Step | Type | Result |
|---|---|---|
| Idea | `/factory-intake` "Customers can request refunds" | WI-0001 created. **You approve** |
| What | `/factory-specify` | Claude asks questions and writes `spec.md`. **You approve** |
| Choices | `/factory-adr` (if needed) | One note per big decision. **You confirm** |
| How | `/factory-plan` | `plan.md` and `tasks.md`. **You approve** |
| Later | `/factory-build`, `/factory-verify`, `/factory-review`, `/factory-release` | Code, evidence, review, version |

Each step is a normal git branch and pull request. The merged pull request is the approval record.

## 6. Working as a team

- **Two people, two features:** Ana does refunds, Ben does invoices. Different folders, no clash.
- **Two people, one feature:** split the tasks. A claim marks a task as taken, so nobody builds it twice:
  `python3 tools/docs/factory.py claim SPEC-0001 T-02 --who "Ana"`. One task = one pull request.
- **Many microservices:** one repository per service, each with its own docs. A change across services gets one
  **RFC** (`/factory-design`); each service links to it.

## 7. Changing a feature that is already built

```mermaid
flowchart LR
  A["New work item<br/>/factory-intake 'change X'"]:::you --> B["Change the spec<br/>reviewed PR + change-log line"]:::you
  B --> C["Plan the difference<br/>only what changes"]:::ai --> D["Build, verify, review<br/>same as a new feature"]:::ai
  classDef you fill:#ffe9dc,stroke:#d9480f,color:#1f2328;
  classDef ai fill:#dff3ea,stroke:#0b6e4f,color:#1f2328;
```

Never edit an approved spec directly. A large new part gets a new spec that links to the old one. Every requirement
keeps its ID, so Claude can always trace what was done and why.

## 8. Do and don't

| Do | Don't |
|---|---|
| Start every session with `/factory` | Ask Claude to approve for you (hooks block it) |
| Read every draft before approving | Edit an approved spec by hand |
| Approve in a normal terminal | Edit `tools/docs/`, `docs/templates/` or the gate log |
| Finish with `/factory-handover` | Use `--no-verify` or force-push |
| Keep one feature moving at a time | Write code before the spec is approved |

## 9. If something looks wrong

| Problem | Fix |
|---|---|
| Cannot find `/factory:next` | In a project that has the kit, use `/factory` and the hyphen names (`/factory-intake`). Otherwise run `/reload-plugins`. |
| "tools/docs/factory.py is missing" | The project is not on the kit yet. Run `/factory:init` once. |
| Wrong Python version | Use Python 3.10 or newer: `python3 --version`. |
| Work item shows **blocked** | Only a person can set it active again: `python3 tools/docs/factory.py approve WI-0001 --status active`. Pass `--blocked` in a handover only when something truly blocks. |
| Confirm prompt says "not confirmed" | You mistyped the ID. Run the command again and type the ID exactly. |
| Check the documents | `python3 tools/docs/check_docs.py` should print 0 errors. |

Based on docs-factory kit 2.1.0. See [README.md](README.md) for the full reference.
