---
name: sdd-html-feature-skill-md
description: 'Experimental. Visual Spec-Driven Development with one Markdown page per feature, rendered inline. Use when the project asks for the Markdown variant of the SDD workflow. Not for tiny fixes.'
license: MIT
metadata:
  version: "0.1.0-experiment"
  tags: [spec-driven-development, markdown, design-review, approval-gates, experiment]
---

# Markdown SDD (experiment)

Same gates as the HTML skill (design, spec, architecture, then build, QA and grade), but the source of truth is one Markdown file, `sdd/<feature>.md`. Diagrams are inline SVG, wireframes are PNG files under `sdd/assets/<feature>/`. `scripts/md_view.py` renders a tab for chat.

Start from [templates/feature.md](templates/feature.md). Copy it to `sdd/<feature>.md` and keep all six tabs: Design, Spec, Architecture, Build, Verify, Approvals. A tab that does not apply gets `> status: n/a` with the reason.

## Page layout

- Frontmatter: `sdd-id`, `sdd-summary`, `sdd-status`, `sdd-updated`, `sdd-covers`. `sdd_index.py` reads these, same as for SPEC.md.
- `# Title`, then one `## <Tab>` section per tab.
- Under each tab heading, one line `> status: <value>` (allowed: approved, awaiting approval, in progress, not started, blocked, needs work, n/a, skipped, unavailable, done, pass).
- `### At a glance`: the screenful a reader decides from. End it with exactly one line `**Gate:** ...`.
- `### Detailed report`: everything else, including Current system, Alternatives, traceability and "Checks run on this page".

## Markdown subset

The renderer understands: headings, paragraphs, `-` and `1.` lists (nested by indent), pipe tables, fenced code, `>` quotes, `---`, **bold**, *italic*, `` `code` ``, `[links](url)`, `![images](path)`, and raw HTML blocks. A raw HTML block starts with a line beginning `<` and ends at the next blank line, so do not put blank lines inside an `<svg>`. Inline `<span>`, `<br>`, `<kbd>`, `<sub>`, `<sup>`, `<mark>`, `<small>`, `<b>`, `<i>`, `<u>`, `<em>`, `<strong>` and `<code>` are allowed in text. No `<script>`, no remote URLs, no CSS `@import`.

## Diagrams and visuals

- **Hero and flow diagrams:** write an inline `<svg class="dg" viewBox="...">` in At a glance. Use the classes `n` (node), `ex` (existing), `new`, `chg` (changed), `def` (deferred), `hd` (header band), `fr` (failure frame), `ln` (line), `ar` (arrow fill), `t` and `h` (text). Each diagram must be followed by a "Text equivalent:" paragraph, and failure IDs (F1, F2) are never renumbered.
- **Full wireframes (frontend, fullstack):** write each wireframe as a self-contained HTML file in `sdd/assets/<feature>/wf-<name>.html`, then make the PNG:
  `python3 <skill-dir>/scripts/wire_png.py sdd/assets/<feature>/wf-<name>.html sdd/assets/<feature>/wf-<name>.png --width 880 --height 640`
  It uses firefox or chromium headless (or `$SDD_BROWSER`). Embed the PNG in the report with `![alt text](assets/<feature>/wf-<name>.png)`, relative to `sdd/`.
- Images and SVG files are embedded as data URIs in the chat render, so they need no network.

## Rendering in chat

Run the lint before every stop, then render the tab:

```bash
python3 <skill-dir>/scripts/md_view.py --check sdd/<feature>.md
python3 <skill-dir>/scripts/md_view.py sdd/<feature>.md design --out /tmp/sdd-<feature>-design.html   # HTML fragment
python3 <skill-dir>/scripts/md_view.py sdd/<feature>.md design --format md                             # Markdown fallback
```

- **Claude desktop app:** call `mcp__visualize__read_me` once, then pass the `--out` file's full contents to `mcp__visualize__show_widget` as `widget_code`, byte for byte. Use a short snake_case `title`.
- **Hosts without an HTML renderer:** print the `--format md` output unedited.
- Deliver the output as is. Do not paraphrase the gate line.

## Gates and the rest of the workflow

The gates, approval rules, reviewer rules, budgets and fix rounds are the same as in `sdd-html-feature-beta`, and that skill's `SKILL.md` is the reference. Two differences: the Approvals tab is a table in Markdown, and the spec index reads `sdd/<feature>.md` directly. Read [references/markdown-page.md](references/markdown-page.md) for the exact tab rules.

## Limits of this experiment

- Renders only the subset above. Anything else passes through as text.
- The PNG wireframe step needs firefox or chromium on the machine. Without one, `wire_png.py` says so and the wireframe stays a text description.
- The HTML fragment is not checked for layout or accessibility beyond the lint.
