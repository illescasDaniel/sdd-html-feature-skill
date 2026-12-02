# Troubleshooting

| Symptom (script message) | Cause | Fix |
|---|---|---|
| `tab design: the detailed report has no full wireframe` (warning) | The Design detail has no `<section id="d-wire">` | For frontend or fullstack, add the full wireframe; otherwise add a `Wireframe: N/A` line with the reason |
| `duplicate id "..."` | Two elements share an id, often a wireframe id that collides with the hero or a diagram | Rename one; wireframe ids start with `wf-` |
| `duplicate id` on a page whose QA or Grade tab was copied from Verify | Copying the Verify panel repeats its ids | Rename the copied `v-` ids in each copy (for example `q-`, `g-`) |
| `has unbalanced <div> tags; refusing to emit a truncated copy` | An unclosed element, or a stray `<div`, inside a panel | Fix the markup in that panel |
| `a comment contains <div or </main>` | An HTML comment that the panel extractor would misread | Reword or remove the comment |
| stderr: `emitted the glance only` | The full copy is over 12 KB (expected) | Pass the output to the renderer as is |
| stderr: `even the glance-only html is N bytes` | The glance itself is too large | Shorten the glance, or use `--format md` |
| `status chip '...' is not in the allowed vocabulary`, or `its tab button has no status chip` | A misspelled or missing chip on the tab button | Use one of the listed statuses (review-page.md) |
| `remote asset: <img src> loads from the network` or `remote @import or url()` | The page loads something from the web | Inline it as a data URI or SVG, or remove it |
| `still has template placeholders (class tpl)` | Example text left in an approved, done or passed tab | Replace every `class="tpl"` element, and delete the `<script data-sample>` block |
| `required tab ... is missing` | A tab was removed | Restore it with status `n/a` and the reason; never remove tabs |
| `INDEX.md missing` or `INDEX.md is out of date` | A page's meta tags changed after the index was built | Run `sdd_index.py write` |
| `missing sdd-...`, `sdd-status ... is not one of`, `is not SDD-<number>`, `is not a YYYY-MM-DD date` | A lifecycle field is absent or misspelled | Fix the tag in the page `<head>`, or the frontmatter of a Markdown spec (spec-index.md) |
| `superseded but no sdd-superseded-by` or `is not a known sdd-id` | The replacement spec is missing or misnamed | Name an existing page's `sdd-id` |
| `duplicate sdd-id` | A page was copied without a new id | Give the newer page `sdd_index.py next-id` |
| warning: `no sdd-* meta tags (older spec?)` or `no sdd-* frontmatter (older spec?)` | A spec from before version 1.2.0 | Add the fields; until then the index lists it as status unknown |
| warning: `done but no sdd-covers` or `matches no file` | Agents cannot find the spec from the code | Set `sdd-covers` to the paths actually changed |
