# Markdown page rules

The lint is `python3 <skill-dir>/scripts/md_view.py --check sdd/<feature>.md`. Exit 1 means errors; warnings are advisory.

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

## Approvals

Record only approvals received in chat, one table row each: gate, date, approved content, the user's words. A review result or a self-check is never an approval.
