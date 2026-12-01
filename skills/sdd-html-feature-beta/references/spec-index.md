# Spec index and lifecycle status

Each feature page records its own lifecycle in `<head>` meta tags. `scripts/sdd_index.py` builds `sdd/INDEX.md` from them (HTML pages with tab panels or `sdd-*` tags, and Markdown `SPEC.md` files of older features; previews and design notes are skipped): one line per spec with its id, title, status, date, summary and the code it covers. The index is generated, never edited by hand, and is not a second source of truth: each page stays authoritative.

## Fields

```html
<meta name="sdd-id" content="SDD-004">            <!-- sdd_index.py next-id; never reuse or change an id -->
<meta name="sdd-summary" content="One line a reader can decide on without opening the page">
<meta name="sdd-status" content="in-progress">    <!-- in-progress | paused | done | dropped | superseded -->
<meta name="sdd-updated" content="2026-12-01">    <!-- last status or content change -->
<meta name="sdd-covers" content="src/export/**">  <!-- one tag per file, folder or glob; relative to the project root -->
<meta name="sdd-superseded-by" content="SDD-007"> <!-- only with status superseded -->
```

A Markdown `SPEC.md` (from the older `sdd-feature` workflow) carries the same keys as YAML frontmatter, beside any existing frontmatter: `sdd-id: SDD-002`, `sdd-status: done`, `sdd-covers: [src/export/**, tests/test_export.py]` and so on.

## Status and what an agent changing code follows

| Status | Set when | What wins |
|---|---|---|
| `in-progress` | The page is created (design) | The spec. Changes to its behaviour go through its gates |
| `paused` | Only when the user pauses the feature | The code. Resume the plan only when the user says so; say what the spec still intends |
| `done` | Handoff, after the user accepts the Verify result | The code. The spec is history: never change code back to match it. New behaviour is a new feature or a reopened gate |
| `dropped` | Only when the user drops the feature | The code. Ignore the spec; build none of it |
| `superseded` | Only when the user replaces it with another spec | The spec named in `sdd-superseded-by` |

## When the skill updates it

- **Design:** set id (`next-id`), summary, `in-progress` and today's date.
- **Architecture approved:** set `sdd-covers` to the planned Create/Modify paths (use folders or globs rather than listing every file).
- **Handoff:** replace `sdd-covers` with the paths actually changed. Set `done` when the user's reply to the handoff accepts the result ("looks good", "commit", "ship it"); a request for changes keeps it `in-progress`.
- **Pause, drop or supersede:** only on the user's words. Record the reason in the header and the date in `sdd-updated`.
- After every change, run `sdd_index.py write` then `sdd_index.py check`.

Limitation: the script trusts each page's meta tags; it does not compare them with the tabs or detect covered code that changed outside the workflow.

Tab status chips are separate: they track the gates inside one feature; `sdd-status` tracks the whole feature.

## Commands

Run from the project root: `python3 <skill-dir>/scripts/sdd_index.py [--dir sdd] [--root .] <command>` (`--dir` defaults to `sdd`, or `specs` when there is no `sdd` folder). `--root` defaults to the parent of `--dir`; pass `--root <project root>` when the pages folder is nested (for example `docs/specs`).

| Command | Does |
|---|---|
| `write` | Regenerate `INDEX.md` (active, done, then dropped and superseded; pages without metadata last) |
| `check` | Errors: missing or invalid fields, unknown status, duplicate id, a superseded page without a known target, an out-of-date `INDEX.md`. Warnings: a page with no metadata, a `done` page without `sdd-covers` or with a path that matches no file |
| `covers PATH...` | List the specs whose `sdd-covers` match these files |
| `next-id` | Print the next free `SDD-n` |

## Paragraph for project instructions

Offer this to the user for `AGENTS.md` or `CLAUDE.md`, with `<skill-dir>` replaced by the installed skill path (or drop that command: the index alone is enough). Add it only once the user agrees:

> **Specs.** Feature specs live in `sdd/`; `sdd/INDEX.md` lists each with its status and the code it covers. Before changing code, check the index (or run `python3 <skill-dir>/scripts/sdd_index.py covers <files>`). `in-progress`: follow the spec and its approval gates. `paused`, `done` or `dropped`: the code is the truth; do not change code to match the spec, and ask the user before resuming paused work. `superseded`: follow the newer spec.
