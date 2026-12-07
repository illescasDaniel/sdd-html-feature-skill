#!/usr/bin/env python3
"""Render one tab of a Markdown feature page for chat, or check the page's structure (standard library only).

  md_view.py PAGE.md TAB [--format html|md] [--out FILE]
  md_view.py --check PAGE.md

TAB: design, spec, arch, build, verify, appr (aliases: architecture, approvals), or proposal: the Design, Spec and
  Architecture glances in one view, ending with Design's single approval gate (the chat view of the one approval).
html (default): a self-contained fragment for an HTML renderer (Claude desktop show_widget, T3 html_render, Codex visualize):
  a header with the tab's status, its "At a glance" open, the detailed report in one <details>, a source line.
  Local images (PNG, JPG, GIF, WEBP, SVG) are embedded inline, so the fragment works without the page's folder.
md: the tab's "At a glance" as Markdown, only for a host with no HTML renderer at all (never Claude desktop, T3 Code or
  Codex, unless their renderer returned an error). Raw HTML blocks (diagrams) become a placeholder.
--out FILE (html only): write the fragment to FILE and print its absolute path. Writing the file is not rendering: pass
  it to the host's renderer.

Subset of Markdown understood: ATX headings, paragraphs, - and 1. lists (nested by indent), GFM pipe tables,
fenced code (a ```mermaid fence is shown as labelled Mermaid source), > quotes, --- rules, **bold**, *italic*, `code`, [links](url), ![images](path), and raw HTML blocks
(a line starting with <, up to the next blank line) passed through unchanged. Inline <span>, <br>, <kbd>, <sub>,
<sup>, <mark>, <small>, <b>, <i>, <u>, <em>, <strong> and <code> tags are allowed in text. No scripts, no remote assets.

--check: structural lint. Exit 0 with warnings only, 1 on errors, 2 on wrong usage.
"""

import html as htmllib
import re
import sys
from pathlib import Path

from md_render import (  # noqa: E402  (the renderer sits beside this file)
    FENCE,
    PROPOSAL_TABS,
    STATUS_CLASS,
    TAB_NAMES,
    html_fragment,
    markdown_view,
    mermaid_blocks,
    mermaid_type,
    proposal_fragment,
    proposal_markdown,
)

TABS = {"design": "design", "spec": "spec", "arch": "arch", "architecture": "arch", "build": "build",
        "verify": "verify", "appr": "appr", "approvals": "appr"}

VIEWS = tuple(TABS) + ("proposal",)

REQUIRED_TABS = ("design", "spec", "arch", "build", "verify", "appr")

HTML_LIMIT = 12000  # bytes; the html fragment is copied into a chat widget byte for byte, so keep it this small

# stderr notes for the agent, not the chat: the gate is shown only by the host's renderer call
NEXT_NOTE = ("md_view: next: pass this file to the host's HTML renderer now (Claude desktop: mcp__visualize__show_widget; "
             "T3 Code: html_render; Codex: visualize{\"path\":...}); writing the file is not rendering.")
MD_NOTE = ("md_view: note: Markdown is only for a host with no HTML renderer at all; in Claude desktop, T3 Code or Codex "
           "render the html view unless the renderer returned an error you quoted.")

FEATURE_STATUS = ("in-progress", "paused", "done", "dropped", "superseded")

META_REQUIRED = ("sdd-id", "sdd-summary", "sdd-status", "sdd-updated")

REMOTE_TAG = re.compile(r"<(img|script|iframe|link|source|video|audio|embed|object|image|use)\b[^>]*"
                        r"\b(src|href|srcset|data|xlink:href)\s*=\s*[\"']?(https?:)?//", re.I)

REMOTE_MD_IMG = re.compile(r"!\[[^\]]*\]\(\s*(https?:)?//", re.I)

LOCAL_REFS = (re.compile(r"!\[[^\]]*\]\(([^)\s]+)\)"), re.compile(r'\ssrc="([^"]*)"'))

ID_ATTR = re.compile(r'\sid="([^"]+)"')

FAILURE_ID = re.compile(r"\bF\d+\b")

SCENARIO_ID = re.compile(r"\bS\d+\b")

DESIGN_LINE = re.compile(r"^\*\*(Design file|UI design):\*\*", re.M)

NO_QUESTIONS = re.compile(r"^\W*(none|no open questions)\b", re.I)

def emit(text: str) -> None:
    buffer = getattr(sys.stdout, "buffer", None)  # a real terminal or pipe; StringIO in tests has no buffer
    if buffer is not None:
        buffer.write(text.encode("utf-8"))
    else:
        sys.stdout.write(text)

def fail(msg: str) -> int:
    print("md_view: " + msg, file=sys.stderr)
    return 1

def fenced_lines(lines):
    """Yield (index, line, fenced); fenced is True for every line inside or on a code fence."""
    fence = None
    for i, line in enumerate(lines):
        m = FENCE.match(line)
        if fence is None and m:
            fence = m.group(1)
            yield i, line, True
        elif fence is not None:
            if line.strip().startswith(fence) and not line.strip()[len(fence):].strip(fence[0]).strip():
                fence = None
            yield i, line, True
        else:
            yield i, line, False

def unfenced(lines):
    return "\n".join(line for _, line, fenced in fenced_lines(lines) if not fenced)

def split_frontmatter(text: str):
    """(meta, body lines). Frontmatter is optional but must close when opened."""
    lines = text.split("\n")
    meta = {}
    if lines and lines[0].strip() == "---":
        end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
        if end is None:
            raise ValueError("frontmatter starts with --- but never ends with ---")
        for line in lines[1:end]:
            m = re.match(r"^([\w-]+):\s*(.*)$", line)
            if m:
                meta.setdefault(m.group(1).lower(), m.group(2).strip().strip("\"'"))
        lines = lines[end + 1:]
    return meta, lines

def page_title(lines) -> str:
    for _, line, fenced in fenced_lines(lines):
        m = None if fenced else re.match(r"^#\s+(.+?)\s*$", line)
        if m:
            return m.group(1)
    return ""

def split_tabs(lines):
    """Each '## ' section in order: {'name', 'id' (None when unknown), 'lines'}."""
    tabs, cur = [], None
    for _, line, fenced in fenced_lines(lines):
        m = None if fenced else re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            name = m.group(1)
            cur = {"name": name, "id": TABS.get(name.lower()), "lines": []}
            tabs.append(cur)
        elif cur is not None:
            cur["lines"].append(line)
    return tabs

def h3_index(lines, title):
    for i, line, fenced in fenced_lines(lines):
        if not fenced and line.strip().lower() == "### " + title.lower():
            return i
    return None

def split_tab(lines):
    """Status, At a glance lines (or None), Detailed report lines (or None), and lines before the glance."""
    status = None
    for line in lines:
        m = re.match(r"^>\s*status:\s*(.+?)\s*$", line, re.I)
        if m:
            status = m.group(1)
            break
    g = h3_index(lines, "At a glance")
    r = h3_index(lines, "Detailed report")
    glance = None
    if g is not None:
        end = r if (r is not None and r > g) else len(lines)
        glance = lines[g + 1:end]
    report = lines[r + 1:] if r is not None else None
    before_end = g if g is not None else (r if r is not None else 0)
    before =[l for l in lines[:before_end] if l.strip() and not re.match(r"^>\s*status:", l, re.I)]
    return {"status": status, "glance": glance, "report": report, "before": before,
            "order_ok": not (g is not None and r is not None and r < g)}

def check_diagrams(lines, errs):
    """Cheap structural check of each ```mermaid block; mermaid_check.py parses them for real."""
    for number, source in mermaid_blocks(lines):
        if not source.strip():
            errs.append("mermaid block at line %d is empty" % number)
        elif mermaid_type(source) is None:
            errs.append("mermaid block at line %d does not start with a diagram type (for example sequenceDiagram, "
                        "flowchart TD, stateDiagram-v2, classDiagram, erDiagram)" % number)

def tab_text(seen, tid):
    return "\n".join(seen[tid]["lines"]) if tid in seen else ""

def open_questions(glance_lines):
    """Item lines under '#### Open questions' in a glance (empty when none, or when the section says so)."""
    items, inside = [], False
    for line in glance_lines:
        if re.match(r"^#{3,6}\s+open questions\s*$", line.strip(), re.I):
            inside = True
        elif inside and (re.match(r"^#{1,6}\s", line.strip()) or line.startswith("**Gate:**")):
            break
        elif inside and line.strip() and not NO_QUESTIONS.match(line.strip()):
            items.append(line.strip())
    return items

def check_proposal(seen, errs, warns):
    """The proposal is one approval over Design, Spec and Architecture, so the three must mirror each other."""
    design = seen.get("design")
    if design is None:
        return
    status = (split_tab(design["lines"])["status"] or "").lower()
    approved = status == "approved"
    problems = errs if approved else warns
    if status.startswith("n/a"):
        return
    spec_ids = set(SCENARIO_ID.findall(tab_text(seen, "spec")) + FAILURE_ID.findall(tab_text(seen, "spec")))
    for fid in sorted(set(FAILURE_ID.findall(tab_text(seen, "design"))), key=lambda x: int(x[1:])):
        if fid not in spec_ids:
            problems.append("mirror: failure %s is in Design but not in Spec; every design failure maps to a scenario" % fid)
    for tid in ("arch", "build", "verify"):
        for sid in sorted(set(SCENARIO_ID.findall(tab_text(seen, tid))), key=lambda x: int(x[1:])):
            if sid not in spec_ids:
                problems.append("mirror: scenario %s is used in %s but not defined in Spec" % (sid, TAB_NAMES[tid]))
    if approved:
        glance = split_tab(design["lines"])["glance"] or []
        for item in open_questions(glance):
            errs.append("Design is approved but an open question remains: %s" % item[:80])
        for tid in ("spec", "arch"):
            other = (split_tab(seen[tid]["lines"])["status"] or "").lower() if tid in seen else ""
            if other not in ("approved", "n/a", "done", "pass"):
                errs.append("Design is approved but %s is '%s': the one approval covers Design, Spec and Architecture"
                            % (TAB_NAMES[tid], other or "missing"))
        rows = [l for l in tab_text(seen, "appr").split("\n") if l.startswith("|") and "(none yet)" not in l
                and not re.match(r"^\|\s*:?-{3,}", l) and not l.lower().startswith("| gate")]
        if not rows:
            errs.append("Design is approved but the Approvals tab has no row for it")

def check(path: Path, text: str) -> int:
    errs, warns = [], []
    meta, lines = split_frontmatter(text)
    for key in META_REQUIRED:
        if not meta.get(key):
            errs.append("frontmatter has no %s" % key)
    if meta.get("sdd-id") and not re.fullmatch(r"SDD-\d+", meta["sdd-id"]):
        errs.append("sdd-id %s is not SDD-<number>" % meta["sdd-id"])
    if meta.get("sdd-status") and meta["sdd-status"] not in FEATURE_STATUS:
        errs.append("sdd-status %r is not one of %s" % (meta["sdd-status"], ", ".join(FEATURE_STATUS)))
    if meta.get("sdd-updated") and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", meta["sdd-updated"]):
        errs.append("sdd-updated %r is not a YYYY-MM-DD date" % meta["sdd-updated"])
    if not page_title(lines):
        errs.append("no '# Title' heading")

    tabs = split_tabs(lines)
    seen = {}
    for t in tabs:
        if t["id"] is None:
            warns.append("unknown section '## %s' is ignored (use Design, Spec, Architecture, Build, Verify, Approvals)" % t["name"])
            continue
        if t["id"] in seen:
            errs.append("tab %s appears twice" % t["id"])
        seen[t["id"]] = t
    for tid in REQUIRED_TABS:
        if tid not in seen:
            errs.append("required tab %s is missing (add it with status n/a and a reason; never remove tabs)" % TAB_NAMES[tid])

    for tid, t in seen.items():
        tab = split_tab(t["lines"])
        label = TAB_NAMES[tid]
        if not tab["status"]:
            errs.append("%s: no status line (write '> status: <value>' under the heading)" % label)
        elif tab["status"].lower() not in STATUS_CLASS:
            errs.append("%s: status %r is not in the vocabulary (%s)" % (label, tab["status"], ", ".join(STATUS_CLASS)))
        elif tab["status"].lower() in ("approved", "done", "pass") and re.search(r"\b(TODO|TBD)\b", "\n".join(t["lines"])):
            errs.append("%s is %s but still has TODO/TBD text" % (label, tab["status"]))
        if tab["before"]:
            warns.append("%s: text before '### At a glance' is not shown in chat; move it into the glance or the report" % label)
        if not tab["order_ok"]:
            errs.append("%s: '### Detailed report' comes before '### At a glance'" % label)
        if tab["glance"] is None and tid != "appr":
            errs.append("%s: no '### At a glance' section" % label)
        if tab["report"] is None:
            errs.append("%s: no '### Detailed report' section" % label)
        if tab["glance"] is not None:
            gate_lines = [l for l in tab["glance"] if l.startswith("**Gate:**")]
            if tid in ("design", "verify") and len(gate_lines) != 1:
                errs.append("%s: the At a glance needs exactly one '**Gate:** ...' line (found %d)" % (label, len(gate_lines)))
            elif tid not in ("design", "verify", "appr") and len(gate_lines) > 1:
                errs.append("%s: the At a glance has %d '**Gate:**' lines; only Design (the approval) and Verify (the handoff) "
                            "carry one, the other tabs at most one" % (label, len(gate_lines)))
            glance_text = "\n".join(tab["glance"])
            report_text = "\n".join(tab["report"] or [])
            if tid == "design" and not (tab["status"] or "").lower().startswith("n/a"):
                if not re.search(r"```mermaid|<svg|<img|!\[", glance_text):
                    warns.append("Design: the At a glance has no diagram (a ```mermaid block, an inline SVG or an image); add one, or say why none applies")
                if not DESIGN_LINE.search(report_text):
                    warns.append("Design: the detailed report has no '**Design file:**' line (UI features: the design tool file and frames) "
                                 "or '**UI design:** N/A - reason' line")
            if re.search(r"\bQ\d+\.", report_text) and "questions" not in glance_text:
                warns.append("%s: open questions (Q1, ...) are in the report but not in the At a glance" % label)
        svgs = len(re.findall(r"<svg\b", "\n".join(t["lines"])))
        if svgs > len(re.findall(r"Text equivalent", "\n".join(t["lines"]), re.I)):
            warns.append("%s: a diagram has no 'Text equivalent' paragraph" % label)

    check_diagrams(lines, errs)
    check_proposal(seen, errs, warns)

    raw = unfenced(lines)
    for m in re.finditer(r"<script\b", raw, re.I):
        errs.append("a <script> is not allowed in a Markdown page (no scripts; use the glance text and tables)")
        break
    if REMOTE_TAG.search(raw) or REMOTE_MD_IMG.search(raw):
        errs.append("a remote asset loads from the network; inline it or add the file under assets/")
    if re.search(r"@import|url\(\s*['\"]?(?:https?:)?//", raw, re.I):
        errs.append("remote @import or url() is not allowed")
    for pattern in LOCAL_REFS:
        for m in pattern.finditer(raw):
            ref = htmllib.unescape(m.group(1))
            if re.match(r"(data:|https?:|//|#)", ref, re.I):
                continue
            if not (path.parent / ref).is_file():
                errs.append("image %s not found next to the page" % ref)
    ids = ID_ATTR.findall(" " + raw)
    for dup in sorted({i for i in ids if ids.count(i) > 1}):
        errs.append('duplicate id "%s" in the page' % dup)

    for w in warns:
        print("warning: " + w)
    for e in errs:
        print("error: " + e)
    print("%s: %d error(s), %d warning(s)" % (path, len(errs), len(warns)))
    return 1 if errs else 0

def take_option(args, name):
    if name not in args:
        return None
    i = args.index(name)
    if i + 1 >= len(args):
        raise ValueError("%s needs a value" % name)
    value = args[i + 1]
    del args[i:i + 2]
    return value

def render_proposal(page: Path, lines, fmt, out_file) -> int:
    by_id = {t["id"]: split_tab(t["lines"]) for t in split_tabs(lines) if t["id"] in PROPOSAL_TABS}
    missing = [TAB_NAMES[t] for t in PROPOSAL_TABS if t not in by_id]
    if missing:
        return fail("%s has no '## %s' section" % (page, "', '## ".join(missing)))
    title = page_title(lines) or page.stem
    if fmt == "md":
        emit(proposal_markdown(title, str(page), by_id))
        print(MD_NOTE, file=sys.stderr)
        return 0
    try:
        fragment = proposal_fragment(title, str(page), by_id, page.resolve().parent)
    except ValueError as exc:
        return fail(str(exc))
    size = len(fragment.encode("utf-8"))
    if size > HTML_LIMIT:
        return fail("the proposal view is %d bytes (> %d). Shorten the three At a glance sections, or render the tabs one at "
                    "a time (design, spec, arch) (Design carries the approval gate)." % (size, HTML_LIMIT))
    if out_file:
        Path(out_file).write_text(fragment, encoding="utf-8")
        print(Path(out_file).resolve())
        print(NEXT_NOTE, file=sys.stderr)
        return 0
    emit(fragment)
    return 0

def main(argv) -> int:
    args = list(argv)
    try:
        fmt = take_option(args, "--format") or "html"
        out_file = take_option(args, "--out")
    except ValueError as exc:
        return fail(str(exc))
    if fmt not in ("html", "md"):
        return fail("--format must be html or md")
    if out_file and fmt != "html":
        return fail("--out works with --format html only")
    do_check = "--check" in args
    args = [a for a in args if a != "--check"]
    if (do_check and len(args) != 1) or (not do_check and len(args) != 2):
        print(__doc__, file=sys.stderr)
        return 2
    page = Path(args[0])
    try:
        text = page.read_text(encoding="utf-8")
    except OSError as exc:
        return fail("cannot read %s: %s" % (page, exc.strerror))
    if do_check:
        return check(page, text)
    tab_id = "proposal" if args[1].lower() == "proposal" else TABS.get(args[1].lower())
    if tab_id is None:
        return fail("unknown tab %s (use one of: %s, proposal)" % (args[1], ", ".join(REQUIRED_TABS)))
    try:
        _, lines = split_frontmatter(text)
    except ValueError as exc:
        return fail(str(exc))
    if tab_id == "proposal":
        return render_proposal(page, lines, fmt, out_file)
    found =[t for t in split_tabs(lines) if t["id"] == tab_id]
    if not found:
        return fail("%s has no '## %s' section" % (page, TAB_NAMES[tab_id]))
    tab = split_tab(found[0]["lines"])
    title = page_title(lines) or page.stem
    try:
        if fmt == "md":
            emit(markdown_view(title, str(page), tab_id, tab))
            print(MD_NOTE, file=sys.stderr)
            return 0
        fragment = html_fragment(title, str(page), tab_id, tab, page.resolve().parent)
        if len(fragment.encode("utf-8")) > HTML_LIMIT:
            # A chat widget must be copied byte for byte; over the limit the full fragment (detailed report,
            # embedded images) is too large to copy reliably. Send the glance only and say what was left out.
            fragment = html_fragment(title, str(page), tab_id, tab, page.resolve().parent, glance_only=True)
            size = len(fragment.encode("utf-8"))
            print("md_view: full html is over %d bytes; emitted the glance only (%d bytes). Left out: the Detailed "
                  "report and embedded images. Open %s for the full page." % (HTML_LIMIT, size, page), file=sys.stderr)
            if size > HTML_LIMIT:
                return fail("even the glance-only html is %d bytes (> %d); shorten the At a glance section"
                            % (size, HTML_LIMIT))
    except ValueError as exc:
        return fail(str(exc))
    if out_file:
        Path(out_file).write_text(fragment, encoding="utf-8")
        print(Path(out_file).resolve())
        print(NEXT_NOTE, file=sys.stderr)
        return 0
    emit(fragment)
    return 0

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
