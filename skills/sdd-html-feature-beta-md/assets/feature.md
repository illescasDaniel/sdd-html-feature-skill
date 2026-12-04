---
sdd-id: SDD-001
sdd-summary: Export the visible report rows as a CSV file
sdd-status: in-progress
sdd-updated: 2026-12-03
sdd-covers: []
---

# Export report as CSV

Worked example: copy this file to `sdd/<feature>.md`, replace the content, and keep every tab. A tab that does not apply gets `> status: n/a` and a reason, never a deleted section.

## Design

> status: awaiting approval

### At a glance

Users can download the rows they see in the report as a CSV file, so they can open them in a spreadsheet.

<svg class="dg" viewBox="0 0 640 170" role="img" aria-label="Export flow: report to CSV, with failure F1">
  <defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path class="ar" d="M0 0L10 5L0 10z"/></marker></defs>
  <rect class="n ex" x="10" y="50" width="150" height="60" rx="8"/><text class="h" x="85" y="78" text-anchor="middle">Report screen</text>
  <rect class="n new" x="230" y="50" width="150" height="60" rx="8"/><text class="h" x="305" y="78" text-anchor="middle">Build CSV</text>
  <rect class="n new" x="450" y="50" width="170" height="60" rx="8"/><text class="h" x="535" y="78" text-anchor="middle">Browser download</text>
  <path class="ln" d="M160 80H230" marker-end="url(#arr)"/><path class="ln" d="M380 80H450" marker-end="url(#arr)"/>
  <rect class="fr" x="200" y="125" width="240" height="34" rx="6"/><text class="t" x="320" y="147" text-anchor="middle">F1 · over 50 000 rows: refused</text>
</svg>

Text equivalent: the report screen hands its visible rows to a CSV builder (new), and the browser downloads the file. Failure F1: over 50 000 rows, the export is refused with a message and nothing is downloaded.

| Path | What the user sees |
|---|---|
| Success | The file `report-2026-12-03.csv` downloads within two seconds |
| F1 · too many rows | "Narrow the filters to export at most 50 000 rows." |

**Proposed decisions:** only visible columns, in table order; UTF-8 with a BOM so spreadsheets read accents; dates in ISO 8601.

<details class="questions" open>
<summary>Open questions</summary>

**Q1.** Include hidden columns? Options: visible only (recommended) or all columns.

</details>

**Gate:** Reply **design approved** to continue to the spec, or ask for changes first.

### Detailed report

#### Current system

The report table renders rows from `src/report/table.py` (`render_rows`). There is no export today. Source-backed: `src/report/table.py:42`. Unknown: whether the API paginates the rows the table shows.

#### Full wireframe

Frontend and fullstack features show each changed screen in each state. The wireframe source is `csv-export/wf-report.html`; `scripts/wire_png.py` turns it into a PNG, and a real page embeds that PNG with image syntax pointing at `assets/<feature>/wf-report.png`. This example embeds nothing, because the PNG is generated, not shipped with the skill.

Wireframe: the report toolbar gains one "Export CSV" button; the F1 state shows an inline message under the toolbar.

#### Alternatives and reuse

| Option | Trade-off |
|---|---|
| Client-side CSV from the visible rows (proposed) | No backend change; limited to rows already loaded |
| Server endpoint `GET /reports/{id}.csv` | Full data; adds an endpoint and auth checks |

Reuse: the existing `download_file` helper in `src/ui/files.py`.

#### Checks run on this page

None yet.

## Spec

> status: not started

### At a glance

Not started: the spec follows design approval.

**Gate:** After design approval, this tab records the spec for approval.

### Detailed report

Not started. Scenarios S1, S2 and the traceability table are added after design approval.

## Architecture

> status: not started

### At a glance

Not started: the architecture follows spec approval.

**Gate:** After spec approval, this tab records the architecture for approval.

### Detailed report

Not started.

## Build

> status: not started

### At a glance

Not started: implementation follows architecture approval.

**Gate:** After architecture approval, the build runs and QA and the grader follow.

### Detailed report

Not started.

## Verify

> status: not started

### At a glance

Not started: QA and the grader run after the build.

**Gate:** After the grade, reply **accept** to hand the feature over, or ask for changes.

### Detailed report

Not started.

## Approvals

> status: n/a

### At a glance

The record stays empty until the user approves in chat. Add one row per approval received.

### Detailed report

| Gate | Date | Approved content | The user's words |
|---|---|---|---|
| (none yet) | | | |
