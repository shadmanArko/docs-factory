# Constitution review: kit 2.1.0 copy against the original 2.0.0

**Result:** the copy matches the original word for word, except for the differences below. Each one is an intended
2.1.0 change or a part that exists only on the web page. No transcription errors were found.

**How this was checked:** `kit/docs/DOCS_CONSTITUTION.md` was compared word by word with `~/Downloads/Documentation
rules.md` (the 2.0.0 page, exported). Markdown punctuation, links and line wrapping were ignored. The compare found
44 differences, all listed here; 93.7 % of the words are identical.

## A. Intended 2.1.0 changes (now all marked *(2.1.0)* in the text)

| Section | Change |
|---|---|
| top | a note listing the 2.1.0 changes |
| §2 | layout adds `CLAUDE.md`, `.claude/skills/factory*/`, `.agents/skills/factory*/`, `.claude/settings.json`, `docs/work/`; `tools/docs/` lists the new tools |
| §3 | new type `work-item`; a note explaining it; work items join the records that are never reviewed |
| §4 | `assurance_level` required for `work-item`; new keys `change_kind` and `route` |
| §5 | `factory.py next-id` and `new` count numbers from git history |
| §6 | Intake's output is a work item; new paragraph "The route and the ledger" |
| §7 | the change table gets a "Change kind" column; a sentence naming `spike` as the AL0 change kind |
| §8 | new bullet "Work items" |
| §9 | additions to rules 9, 10 and 12; new rule 15 "Every session hands over" |
| §14 | DOC016 warns on drafts; DOC020; rows "Definition of Ready and Done" and "Agent guard" |
| §16 | new kit files (`docslib.py`, `factory.py`, `test_factory.py`, `hooks/guard.py`, `sync_kit.py`, the skills); `CLAUDE.md` and `SECURITY.md` among the files created; kit and plugin modes |
| §21 | rule 9: the handover log and the board |
| §23 | row "Station skills and hooks" |
| §24 | row "Agent skills and plugins" |

Seven of these were first left unmarked. This commit marks them: §2 `CLAUDE.md` and `tools/docs/` lines, §3 "work
items", §4 `work-item` in `assurance_level`, §7 `spike` sentence, §16 `sync_kit.py`, and §16 `CLAUDE.md` and
`SECURITY.md`.

## B. Parts of the web page that are not rule text (left out on purpose)

| Original | Why left out |
|---|---|
| header line "DOC-0001 · documentation constitution · kit 2.0.0 · active · reviewed …" | the same facts are in the front matter |
| the flow drawing and its caption "Every change walks this line; … feeds back into specs." | page-only; could come back as a Mermaid flow in §6 |
| §6 "The drawing at the top of this page shows this path." | refers to the page's drawing |
| the section navigation bar | page-only |
| footer "Read-only copy of platform-base/docs/DOCS_CONSTITUTION.md …" | page-only |

## C. For you to decide

1. The front matter says `owner: Shadman Arko` and `created: 2026-12-20`. The page shows neither, so these were filled
   in. Confirm or correct them.
2. Bring back the flow drawing as a Mermaid diagram in §6? (Optional.)
3. Accept RFC-0001 in your own terminal: `python3 kit/tools/docs/factory.py approve RFC-0001`.
