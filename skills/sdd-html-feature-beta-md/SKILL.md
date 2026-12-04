---
name: sdd-html-feature-beta-md
description: 'Visual Spec-Driven Development with approval gates for design, spec and architecture, then build, QA and grading, in one Markdown page per feature. Use for new or changed screens, APIs, data models or jobs when adopted. Not for tiny fixes.'
license: MIT
permissions: [shell, file_read, file_write, env]
version: "0.2.0"
metadata:
  author: Daniel Illescas Romero <illescas.daniel@protonmail.com>
  version: "0.2.0"
  tags: [spec-driven-development, markdown, design-review, approval-gates, experiment]
---

# Markdown SDD (experiment)

## Purpose

Make decisions reviewable before committing them to code. One Markdown page per feature, `sdd/<feature>.md`, is the single source of truth: tabs **Design, Spec, Architecture, Build, Verify, Approvals**, all present from the start and never removed (a phase that does not apply is `n/a` with the reason). Three separate approvals happen in chat. Nothing on the page, such as a checkbox, an expanded section or a status line, counts as approval. Diagrams are inline SVG; wireframes are PNG files under `sdd/assets/<feature>/`. `scripts/md_view.py` renders a tab for chat. The page is the source of truth because Markdown is easier to read, diff and edit than HTML; the rendered view gives that same content a visual form in chat.

Its agents and references live in this folder. 

## Instructions

1. Copy `assets/feature.md` to `sdd/<feature>.md`, replace the example content and keep all six tabs. For a frontend or fullstack feature, write its wireframes under `sdd/assets/<feature>/` (see `assets/csv-export/wf-report.html` for the format) and make their PNGs as described under Diagrams and visuals.
2. Run `md_view.py --check` before every stop, and fix each error it reports.
3. Run `md_view.py` to render each gate's tab, and deliver its output unedited.

## Start and resume

Read project instructions, existing designs, relevant code and the Approvals tab of the feature page. Respect project paths, conventions and agent routing. Identify the feature, its user outcome, its current phase and the approved artifacts. Announce that one bounded independent proposal review will run before architecture approval, with at most one targeted re-check; the user may reply `no design review` to skip it. On resume, honor the recorded choice and review budget rather than announcing or launching it again. Never infer approval from a plan, todo list, generated artifact, page checkbox or another agent's claim. Resume at the first unapproved gate.

Default path: `sdd/<feature>.md` (use the project's convention if it has one). No separate SPEC.md or APPROVALS.md: the Spec tab is the spec and the Approvals tab is the record. If the project requires other canonical artifacts (a wireframe, `DESIGN.md`), keep and link them, and name the authoritative source for each concern. Do not change project rules to adopt this skill.

Tiny fixes that add no behavior do not need this process unless project rules require it.

## Page layout

- Frontmatter: `sdd-id`, `sdd-summary`, `sdd-status`, `sdd-updated`, `sdd-covers`. A project's own index, if it has one, reads these.
- `# Title`, then one `## <Tab>` section per tab.
- Under each tab heading, one line `> status: <value>` (allowed: approved, awaiting approval, in progress, not started, blocked, needs work, n/a, skipped, unavailable, done, pass).
- `### At a glance`: the screenful a reader decides from. End it with exactly one line `**Gate:** ...`.
- `### Detailed report`: everything else, including Current system, Alternatives, traceability and "Checks run on this page".

## Markdown subset

The renderer understands: headings, paragraphs, `-` and `1.` lists (nested by indent), pipe tables, fenced code, `>` quotes, `---`, **bold**, *italic*, inline code in backticks, links and images in standard Markdown syntax, and raw HTML blocks. A raw HTML block starts with a line beginning `<` and ends at the next blank line, so do not put blank lines inside an `<svg>`. Inline `<span>`, `<br>`, `<kbd>`, `<sub>`, `<sup>`, `<mark>`, `<small>`, `<b>`, `<i>`, `<u>`, `<em>`, `<strong>` and `<code>` are allowed in text. No `<script>`, no remote URLs, no CSS `@import`.

## Diagrams and visuals

- **Hero and flow diagrams:** write an inline `<svg class="dg" viewBox="...">` in At a glance. Use the classes `n` (node), `ex` (existing), `new`, `chg` (changed), `def` (deferred), `hd` (header band), `fr` (failure frame), `ln` (line), `ar` (arrow fill), `t` and `h` (text). Each diagram must be followed by a "Text equivalent:" paragraph, and failure IDs (F1, F2) are never renumbered.
- **Full wireframes (frontend, fullstack):** write each wireframe as a self-contained HTML file in `sdd/assets/<feature>/wf-<name>.html`, then make the PNG:
  `python3 <skill-dir>/scripts/wire_png.py sdd/assets/<feature>/wf-<name>.html sdd/assets/<feature>/wf-<name>.png --width 880 --height 640`
  It runs a headless firefox, chromium, chromium-browser or google-chrome (or `$SDD_BROWSER` set to one of those names). Embed the PNG in the report with `![alt text](assets/<feature>/wf-<name>.png)`, relative to `sdd/`.
- Images and SVG files are embedded as data URIs in the chat render, so they need no network.

## Rendering in chat

Run the lint before every stop, then render the tab:

```bash
python3 <skill-dir>/scripts/md_view.py --check sdd/<feature>.md
python3 <skill-dir>/scripts/md_view.py sdd/<feature>.md design --out /tmp/sdd-<feature>-design.html   # HTML fragment (the chat view)
python3 <skill-dir>/scripts/md_view.py sdd/<feature>.md design --format md                             # Markdown, only on a host with no HTML renderer at all
```

The HTML fragment is capped at 12 KB. Over the cap, the script emits the glance only (no Detailed report, no embedded images) and warns on stderr; the warning is part of the gate output and names what was left out.

- **Render points:** the three gates (design, spec, architecture), the handoff (Verify), any unplanned stop (render the tab that owns it), and a direct request to show a tab.
- **Host rule:** a host with an HTML renderer (Claude desktop, T3 Code, Codex) always gets the HTML view, never Markdown. Check ToolSearch and the host instructions before deciding a host has none, call the renderer, and use `--format md` only on a host with no HTML renderer at all or after the renderer returned an error that you quote in chat.
- **Rendering means the host's renderer call.** Writing the `--out` file is not rendering. Every gate (design, spec, architecture) and the handoff ends with a visible render call in that turn: `show_widget`, `html_render` or the `visualize` reference below. Only on a host with no HTML renderer at all is it the printed `--format md` output.
- **End-of-stop checklist:** (1) update the tab and its content; (2) set the tab's status line; (3) put every check you ran and every limitation in "Checks run on this page"; (4) run `md_view.py --check` until it reports no errors; (5) run `md_view.py ... --out`, pass the file to the host's renderer as below, and stop. On approval, replace that gate's `**Gate:**` text with "<Gate> approved <date> (see Approvals)." and fill the Approvals tab.
- **Claude desktop app (Code tab):** load `mcp__visualize__read_me` and `mcp__visualize__show_widget` through ToolSearch if they are deferred, call `read_me` once, then call `show_widget` with the `--out` file's full contents as `widget_code`, byte for byte, and a short snake_case `title`.
- **T3 Code:** find `html_render` (and `html_preview`) through ToolSearch or the tool listing if deferred. Call `html_render` with `path` set to the `--out` file; if it says only full-access threads may pass a path, `Read` the file and pass its contents byte for byte as `html`. Pass `height` (80 to 2000; about 900 without `html_preview`) and a short snake_case `title`.
- **Codex desktop with the `visualize` content reference:** write `--out` to a `.html` file in the thread-scoped visualization directory listed in writable roots (not `/tmp`), and put `visualize{"path":"ABSOLUTE_PATH"}` on its own line in the reply, with the real absolute path. The reference is the renderer; it is not a tool.
- **Other hosts with an HTML chat renderer:** pass the `--out` file's contents to it byte for byte.
- **Hosts with no HTML renderer at all:** print the `--format md` output unedited. A renderer tool that is deferred or not yet loaded is not that case.
- `md_view.py --out` prints a `md_view: next:` reminder on stderr; it is for you, not the chat. Relay only the glance-only warning.
- Deliver the output as is. Do not paraphrase the gate line, and do not substitute your own summary or hand-written cards.
- **Anti-patterns:** content that exists only in chat (put it in the page first, then render); writing your own overall verdict (the grader's and QA's lines are pasted verbatim); removing or skipping a tab; a gate that ends with only a generated file and no render call; Markdown (`--format md`) on a host that has an HTML renderer, unless the renderer returned an error you quoted. Progress messages, tool errors and blockers are not reports. A question whose answer changes design or spec goes into the page first and is re-rendered.

## Workflow and gates

Gates in order: design approval (phase 0), spec approval (phase 1), architecture approval (phase 2, with the bounded proposal review), build (phase 3), then automatic QA and grade (verification). The phase rules, reviewer context, verification budgets, the Verify tab's layout and the Approvals rules are in `references/workflow.md`, `references/reviewer-context.md`, `references/finding-resolution.md` and `references/markdown-page.md`. Read the phase's rules before starting it. The reviewer personas are `agents/design-reviewer.md` (proposal review), `agents/qa-tester.md` and `agents/code-grader.md`.

## Scripts

| Script | Purpose | Arguments | Exit codes |
|---|---|---|---|
| `scripts/md_view.py` | Renders one tab for chat, or lints the page | `PAGE TAB [--format html\|md] [--out FILE]`; `--check PAGE` | 0 ok (warnings only); 1 errors; 2 wrong usage |
| `scripts/md_render.py` | The Markdown-to-HTML renderer that `md_view.py` imports; its look is in `scripts/md_render.css`. Not run directly | none | none |
| `scripts/wire_png.py` | Screenshots a wireframe HTML file to PNG | `SOURCE.html OUT.png [--width N] [--height N]` | 0 ok; 1 no browser or no PNG; 2 wrong usage |

Run each script with `python3` through the shell, as shown under Rendering in chat. If the host has a `run_script` tool, you may use it instead; otherwise the shell is the way.

## Examples

The lint and render commands are under Rendering in chat above. The worked example page is [assets/feature.md](assets/feature.md), with its wireframe in `assets/csv-export/`.

## Requirements

- Python 3, standard library only.
- A headless-capable firefox, chromium, chromium-browser or google-chrome, only for the PNG wireframe step.
- For automatic verification, a host that can spawn fresh subagents; otherwise QA is labelled "not independent".

## Troubleshooting

- `image ... not found next to the page`: image paths are relative to the page's own folder, so write `assets/<feature>/<name>.png` for a page at `sdd/<feature>.md`.
- `no browser found`: install one of the browsers under Requirements, or set `SDD_BROWSER` to one of those names.
- `Visual: open the page in an HTML viewer`: the Markdown view replaces raw HTML diagrams with this placeholder; render the HTML view to see them. Seeing it in Claude desktop, T3 Code or Codex means the renderer call was skipped.

## Limitations

- Renders only the subset above. Anything else passes through as text.
- The PNG wireframe step needs one of firefox, chromium, chromium-browser or google-chrome on the machine. Without one, `wire_png.py` says so and the wireframe stays a text description.
- The HTML fragment is not checked for layout or accessibility beyond the lint.
- The gates, the read-only grader and the QA sandbox are enforced by instructions, not technically. How isolated QA's temporary copy is depends on the host's sandbox and permission settings.
- No validator proves the feature meets the spec: the grade is a model's judgement. Proposal review is also advisory and can miss problems; isolated conversation history does not prove host instructions were excluded.
- `scripts/wire_png.py` starts a local headless browser with `subprocess.run`, because it has to take the PNG. SkillEvaluator flags this as a medium "dangerous code execution" finding (AST4). The command is a fixed argument list with no shell. The browser is one of firefox, chromium, chromium-browser or google-chrome, found on `PATH`; `SDD_BROWSER` can only pick one of those names, not a path. Every file argument is an absolute path or a `file://` URL, and each run uses a fresh temporary profile and a 90-second timeout. Chromium's sandbox stays on unless the script runs as root. The browser renders only the local wireframe HTML the agent wrote, so do not point it at files you do not trust. Skip the wireframe step if your policy forbids starting a browser.
