# Markdown page rules

The lint is `python3 <skill-dir>/scripts/md_view.py --check sdd/<feature>.md`. Exit 1 means errors; warnings are advisory.

The page is Markdown; the chat view is not. **Host rule:** a host with an HTML renderer (Claude desktop, T3 Code, Codex) always gets the HTML view, never Markdown. Check ToolSearch and the host instructions before deciding a host has none, call the renderer, and use `--format md` only on a host with no HTML renderer at all or after the renderer returned an error that you quote in chat.

## Errors the lint reports

- Frontmatter missing `sdd-id` (SDD-n), `sdd-summary`, `sdd-status` (in-progress, paused, done, dropped, superseded) or `sdd-updated` (YYYY-MM-DD).
- No `# Title`.
- A required tab is missing: Design, Spec, Architecture, Build, Verify, Approvals.
- A tab without a `> status: ...` line, or with a status outside the vocabulary.
- A tab without `### At a glance` (not required for Approvals) or without `### Detailed report`.
- The At a glance does not contain exactly one `**Gate:** ...` line (Approvals excepted).
- `### Detailed report` placed before `### At a glance`.
- A tab marked approved, done or pass that still contains TODO or TBD.
- A `<script>`, a remote image or resource, a remote `@import` or `url()`, a missing local image, or a duplicate `id`.

## Warnings

- Text between the tab heading and `### At a glance` (it is not shown in chat).
- Design (not n/a): no hero visual in the glance, or no Wireframe section in the report.
- Open questions Q1, Q2 in the report but not in the glance.
- An SVG without a "Text equivalent" paragraph.

## Verify

The Verify tab holds the verdict and the QA result, pasted verbatim from the agents' reports, then the findings.

- **Glance:** the grader's verdict line and the QA result line; a scorecard (build gate, QA scenarios, each grade criterion); a findings table with `Q#`/`G#` IDs, label, severity and status; then, under the table, the verbatim **Fix to pass** of each open finding as a list item headed by its ID; what was fixed after grading and not re-graded; not verified; budget used (post-build spawns: two by default, three if the user asked for a re-run; fix rounds, at most two; proposal-review runs counted separately); and the handoff `**Gate:**` line.
- **Detailed report:** the QA scenario runs, then the grader's criteria, scenario map and findings.
- **Pasting:** demote any `#`, `##` or `###` heading in a report to `####`, the only change allowed to reviewer text, because the lint starts a new tab at a `## ` line. If pasted text contains TODO or TBD, keep it and set the tab's status from the grader's verdict line (`needs work` unless the grader says PASS).
- Never write an overall PASS of your own, and never rewrite a reviewer's text, severity, label or verdict beyond the demotion above.

## Approvals

Record only approvals received in chat, one table row each: gate, date, approved content, the user's words. A review result or a self-check is never an approval.
