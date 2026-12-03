#!/usr/bin/env python3
"""Render one tab of a Markdown feature page for chat, or check the page's structure (standard library only).

  md_view.py PAGE.md TAB [--format html|md] [--out FILE]
  md_view.py --check PAGE.md

TAB: design, spec, arch, build, verify, appr (aliases: architecture, approvals).
html (default): a self-contained fragment for an HTML renderer (Claude desktop show_widget, T3 html_render):
  a header with the tab's status, its "At a glance" open, the detailed report in one <details>, a source line.
  Local images (PNG, JPG, GIF, WEBP, SVG) are embedded as data: URIs, so the fragment works without the page's folder.
md: the tab's "At a glance" as Markdown, for hosts without an HTML renderer. Raw HTML blocks (diagrams) become a placeholder.
--out FILE (html only): write the fragment to FILE and print its absolute path.

Subset of Markdown understood: ATX headings, paragraphs, - and 1. lists (nested by indent), GFM pipe tables,
fenced code, > quotes, --- rules, **bold**, *italic*, `code`, [links](url), ![images](path), and raw HTML blocks
(a line starting with <, up to the next blank line) passed through unchanged. Inline <span>, <br>, <kbd>, <sub>,
<sup>, <mark>, <small>, <b>, <i>, <u>, <em>, <strong> and <code> tags are allowed in text. No scripts, no remote assets.

--check: structural lint. Exit 0 with warnings only, 1 on errors, 2 on wrong usage.
"""
import base64
import html as htmllib
import re
import sys
from pathlib import Path

TABS = {"design": "design", "spec": "spec", "arch": "arch", "architecture": "arch", "build": "build",
        "verify": "verify", "appr": "appr", "approvals": "appr"}
TAB_NAMES = {"design": "Design", "spec": "Spec", "arch": "Architecture", "build": "Build",
             "verify": "Verify", "appr": "Approvals"}
REQUIRED_TABS = ("design", "spec", "arch", "build", "verify", "appr")
STATUS_CLASS = {"approved": "ok", "done": "ok", "pass": "ok", "awaiting approval": "wait",
                "in progress": "wait", "not started": "todo", "blocked": "bad", "needs work": "bad",
                "n/a": "todo", "skipped": "todo", "unavailable": "todo"}
FEATURE_STATUS = ("in-progress", "paused", "done", "dropped", "superseded")
META_REQUIRED = ("sdd-id", "sdd-summary", "sdd-status", "sdd-updated")
MIME = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif",
        ".webp": "image/webp", ".svg": "image/svg+xml"}
FENCE = re.compile(r"^\s*(```|~~~)")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
LIST_ITEM = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$")
TABLE_SEP = re.compile(r"^\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?$")
RULE = re.compile(r"^(-{3,}|\*{3,}|_{3,})$")
RAW_START = re.compile(r"^\s{0,3}<(/?[a-zA-Z][\w-]*|!--)")
INLINE_TAG = re.compile(r"</?(?:span|br|kbd|sub|sup|mark|small|b|i|u|em|strong)(?:\s[^<>]*)?/?>")
CODE_SPAN = re.compile(r"(`[^`\n]+`)")
IMG = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)\)")
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
BOLD = re.compile(r"\*\*(.+?)\*\*")
ITALIC = re.compile(r"(?<![\w*])\*(?!\s)([^*]+?)\*(?![\w*])")
SRC_ATTR = re.compile(r'(\ssrc=")([^"]*)(")')
REMOTE_TAG = re.compile(r"<(img|script|iframe|link|source|video|audio|embed|object|image|use)\b[^>]*"
                        r"\b(src|href|srcset|data|xlink:href)\s*=\s*[\"']?(https?:)?//", re.I)
REMOTE_MD_IMG = re.compile(r"!\[[^\]]*\]\(\s*(https?:)?//", re.I)
LOCAL_REFS = (re.compile(r"!\[[^\]]*\]\(([^)\s]+)\)"), re.compile(r'\ssrc="([^"]*)"'))
ID_ATTR = re.compile(r'\sid="([^"]+)"')


def emit(text: str) -> None:
    buffer = getattr(sys.stdout, "buffer", None)  # a real terminal or pipe; StringIO in tests has no buffer
    if buffer is not None:
        buffer.write(text.encode("utf-8"))
    else:
        sys.stdout.write(text)


def fail(msg: str) -> int:
    print("md_view: " + msg, file=sys.stderr)
    return 1


def _first_match(pattern, line):
    """A regex match that the caller has already established exists (keeps the type checker quiet)."""
    m = pattern.match(line)
    if m is None:
        raise ValueError("line does not match %s: %r" % (pattern.pattern, line))
    return m


# ---------- page structure ----------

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


# ---------- Markdown to HTML ----------

def inline_text(s: str) -> str:
    out, pos = [], 0
    for m in INLINE_TAG.finditer(s):
        out.append(_rich(s[pos:m.start()]))
        out.append(m.group(0))
        pos = m.end()
    out.append(_rich(s[pos:]))
    return "".join(out)


def _rich(s: str) -> str:
    s = htmllib.escape(s)
    s = IMG.sub(lambda m: '<img alt="%s" src="%s">' % (m.group(1), m.group(2)), s)
    s = LINK.sub(lambda m: '<a href="%s">%s</a>' % (m.group(2), m.group(1)), s)
    s = BOLD.sub(r"<strong>\1</strong>", s)
    return ITALIC.sub(r"<em>\1</em>", s)


def inline(text: str) -> str:
    out = []
    for k, piece in enumerate(CODE_SPAN.split(text)):
        if k % 2:
            out.append("<code>%s</code>" % htmllib.escape(piece[1:-1]))
        else:
            out.append(inline_text(piece))
    return "".join(out)


def split_row(s: str):
    s = s[1:] if s.startswith("|") else s
    s = s[:-1] if s.endswith("|") and not s.endswith("\\|") else s
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", s)]


def table_html(head, rows) -> str:
    width = len(head)
    body = "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % inline(c) for c in (r + [""] * (width - len(r)))[:width])
                   for r in rows)
    ths = "".join("<th>%s</th>" % inline(c) for c in head)
    return '<div class="scroll"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (ths, body)


def starts_block(lines, i) -> bool:
    line = lines[i]
    s = line.strip()
    if not s:
        return True
    if FENCE.match(line) or HEADING.match(s) or s.startswith(">") or LIST_ITEM.match(line):
        return True
    if RULE.match(s) or RAW_START.match(line):
        return True
    return s.startswith("|") and i + 1 < len(lines) and "|" in lines[i + 1] and bool(TABLE_SEP.match(lines[i + 1].strip()))


def parse_list(lines, i, indent):
    """List items at this indentation starting at lines[i]; returns (html, next index)."""
    ordered = _first_match(LIST_ITEM, lines[i]).group(2)[0].isdigit()
    items = []
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            j = i
            while j < len(lines) and not lines[j].strip():
                j += 1
            nxt = LIST_ITEM.match(lines[j]) if j < len(lines) else None
            if nxt and len(nxt.group(1)) == indent:
                i = j
                continue
            break
        m = LIST_ITEM.match(line)
        if not m:
            break
        depth = len(m.group(1))
        if depth < indent:
            break
        if depth > indent:  # an item indented under no parent: nest it as its own list item
            sub, i = parse_list(lines, i, depth)
            items.append("<li>%s</li>" % sub)
            continue
        body = [m.group(3)]
        i += 1
        while i < len(lines) and lines[i].strip() and not LIST_ITEM.match(lines[i]) \
                and len(lines[i]) - len(lines[i].lstrip()) > indent:
            body.append(lines[i].strip())
            i += 1
        sub = ""
        if i < len(lines):
            nested = LIST_ITEM.match(lines[i])
            if nested and len(nested.group(1)) > indent:
                sub, i = parse_list(lines, i, len(nested.group(1)))
        items.append("<li>%s%s</li>" % (inline(" ".join(body)), sub))
    tag = "ol" if ordered else "ul"
    return "<%s>%s</%s>" % (tag, "".join(items), tag), i


def md_to_html(lines) -> str:
    out, i, n = [], 0, len(lines)
    while i < n:
        line = lines[i]
        s = line.strip()
        if not s:
            i += 1
            continue
        if FENCE.match(line):
            fence = s[:3]
            i += 1
            body = []
            while i < n and not lines[i].strip().startswith(fence):
                body.append(lines[i])
                i += 1
            i += 1
            out.append("<pre><code>%s</code></pre>" % htmllib.escape("\n".join(body)))
            continue
        m = HEADING.match(s)
        if m:
            level = min(max(len(m.group(1)), 3), 6)
            out.append("<h%d>%s</h%d>" % (level, inline(m.group(2)), level))
            i += 1
            continue
        if RULE.match(s):
            out.append("<hr>")
            i += 1
            continue
        if s.startswith(">"):
            body = []
            while i < n and lines[i].strip().startswith(">"):
                body.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            out.append("<blockquote>%s</blockquote>" % md_to_html(body))
            continue
        if s.startswith("|") and i + 1 < n and "|" in lines[i + 1] and TABLE_SEP.match(lines[i + 1].strip()):
            head = split_row(s)
            i += 2
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                rows.append(split_row(lines[i].strip()))
                i += 1
            out.append(table_html(head, rows))
            continue
        if LIST_ITEM.match(line):
            html_list, i = parse_list(lines, i, len(_first_match(LIST_ITEM, line).group(1)))
            out.append(html_list)
            continue
        if RAW_START.match(line):
            block = []
            while i < n and lines[i].strip():
                block.append(lines[i])
                i += 1
            out.append("\n".join(block))
            continue
        para = [s]
        i += 1
        while i < n and not starts_block(lines, i):
            para.append(lines[i].strip())
            i += 1
        text = " ".join(para)
        cls = ' class="note gate"' if text.startswith("**Gate:**") else ""
        out.append("<p%s>%s</p>" % (cls, inline(text)))
    return "\n".join(out)


def strip_raw_html(lines):
    """Markdown view: a raw HTML block (diagram, visual) becomes one placeholder line."""
    out, i, n = [], 0, len(lines)
    fence = None
    while i < n:
        line = lines[i]
        if fence is None and FENCE.match(line):
            fence = _first_match(FENCE, line).group(1)
        elif fence is not None and line.strip().startswith(fence):
            fence = None
        elif fence is None and RAW_START.match(line):
            block = []
            while i < n and lines[i].strip():
                block.append(lines[i])
                i += 1
            if re.search(r"<(svg|img|div|figure|table|picture)\b", "\n".join(block), re.I):
                out.append("_[Visual: open the page in an HTML viewer to see it]_")
            else:  # details, summary and similar wrappers: keep their text, drop the tags
                out.extend(text for text in (re.sub(r"<[^>]+>", "", b).strip() for b in block) if text)
            continue
        out.append(line)
        i += 1
    return out


# ---------- assets ----------

def embed_assets(fragment: str, base: Path) -> str:
    def repl(m):
        src = htmllib.unescape(m.group(2))
        if re.match(r"(data:|https?:|//|#)", src, re.I):
            return m.group(0)
        path = (base / src)
        if not path.is_file():
            raise ValueError("image %s not found next to the page" % src)
        mime = MIME.get(path.suffix.lower())
        if not mime:
            raise ValueError("image %s has an unsupported type (use PNG, JPG, GIF, WEBP or SVG)" % src)
        data = base64.b64encode(path.read_bytes()).decode("ascii")
        return '%sdata:%s;base64,%s%s' % (m.group(1), mime, data, m.group(3))
    return SRC_ATTR.sub(repl, fragment)


# ---------- rendering ----------

CSS = """
.sdd{--ink:var(--text-primary,#172b3a);--line:var(--border,#b8c8ce);--teal:#14b8a6;--vio:#8b5cf6;--amb:#f59e0b;--grn:#22c55e;--blue:#3b82f6;--fail:#f43f5e;color:var(--ink);font:14px/1.55 var(--font-sans,system-ui,sans-serif);margin:0}
.sdd *{box-sizing:border-box}.sdd p,.sdd li{max-width:72ch}.sdd h3{font-size:14px;margin:12px 0 4px}.sdd h4{font-size:13px;margin:10px 0 4px}
.sdd code{font-family:var(--font-mono,ui-monospace,monospace);font-size:12px;background:color-mix(in srgb,var(--teal) 12%,transparent);padding:0 .3em;border-radius:4px;overflow-wrap:anywhere}
.sdd pre{overflow:auto;background:var(--bg-neutral,color-mix(in srgb,var(--teal) 6%,transparent));border:1px solid var(--line);border-radius:6px;padding:8px}
.sdd pre code{background:none;padding:0}
.tabhead{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin:0 0 8px}.crumb{font-weight:500;opacity:.7;font-size:12px}.tabname{font-size:16px;font-weight:500}
.chip{display:inline-block;font-size:11px;font-weight:500;padding:0 8px;border-radius:99px;border:1.5px solid var(--cc,var(--teal));background:color-mix(in srgb,var(--cc,var(--teal)) 15%,transparent);margin:0 4px 3px 0;white-space:nowrap}
.chip.ok{--cc:var(--grn)}.chip.wait{--cc:var(--amb)}.chip.bad{--cc:var(--fail);border-style:dashed}.chip.todo{--cc:var(--vio);border-style:dashed}
section.glance{border:1px solid var(--line);border-left:5px solid var(--teal);border-radius:8px;padding:6px 14px;margin:8px 0}
.note{border-left:4px solid var(--teal);padding:6px 12px;margin:8px 0;background:color-mix(in srgb,var(--teal) 10%,transparent);border-radius:0 6px 6px 0}
.note.gate{border-left-color:var(--amb);background:color-mix(in srgb,var(--amb) 12%,transparent)}
.sdd img{max-width:100%;height:auto;border-radius:6px;display:block;margin:6px 0}
.scroll{overflow:auto;margin:8px 0}table{border-collapse:collapse;width:100%;font-size:13px}
th,td{padding:6px 8px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top;min-width:6rem}thead th{border-bottom:2px solid var(--teal)}
details.report{border-top:1px solid var(--line);margin-top:10px;padding-top:6px}details summary{cursor:pointer;font-weight:500}
.src{font-size:12px;opacity:.7;margin:8px 0 0}
.dg{display:block;width:100%;height:auto;color:var(--ink)}.dg .t{font-size:11px;fill:currentColor}.dg .h{font-size:12px;font-weight:500;fill:currentColor}.dg .tag{font-size:10px;font-weight:500;fill:currentColor}
.dg .n{fill:var(--surface-2,transparent);stroke:currentColor;stroke-width:1.5}.dg .hd{fill:color-mix(in srgb,var(--teal) 22%,transparent);stroke:var(--teal);stroke-width:2}
.dg .ex{fill:color-mix(in srgb,var(--blue) 14%,transparent);stroke:var(--blue)}.dg .chg{fill:color-mix(in srgb,var(--amb) 20%,transparent);stroke:var(--amb)}
.dg .new{fill:color-mix(in srgb,var(--grn) 16%,transparent);stroke:var(--grn);stroke-width:2}.dg .def{fill:color-mix(in srgb,var(--vio) 12%,transparent);stroke:var(--vio);stroke-width:2;stroke-dasharray:5 3}
.dg .fr{fill:color-mix(in srgb,var(--fail) 7%,transparent);stroke:var(--fail);stroke-width:1.5;stroke-dasharray:6 3}.dg .ln{stroke:currentColor;stroke-width:1.5;fill:none}.dg .ar{fill:currentColor}
"""


def html_fragment(title: str, page: str, tab_id: str, tab: dict, base: Path) -> str:
    status = (tab["status"] or "unknown").lower()
    cls = STATUS_CLASS.get(status, "wait")
    glance = md_to_html(tab["glance"] or [])
    report = md_to_html(tab["report"] or []) if tab["report"] else ""
    detail = '<details class="report"><summary>Detailed report</summary>%s</details>' % report if report.strip() else ""
    body = ('<header class="tabhead"><span class="crumb">%s</span><span class="tabname">%s</span>'
            '<span class="chip %s">%s</span></header>\n<section class="glance">%s</section>\n%s\n'
            '<p class="src">Source: <code>%s#%s</code></p>') % (
        htmllib.escape(title), TAB_NAMES[tab_id], cls, htmllib.escape(status), glance, detail,
        htmllib.escape(page), tab_id)
    return embed_assets("<style>%s</style>\n<div class=\"sdd\">\n%s\n</div>\n" % (CSS, body), base)


def markdown_view(title: str, page: str, tab_id: str, tab: dict) -> str:
    status = tab["status"] or "unknown"
    text = "\n".join(strip_raw_html(tab["glance"] or [])).strip()
    return "**%s tab: %s** (%s)\n\n%s\n\nDetailed report: %s#%s\n" % (
        TAB_NAMES[tab_id], status, title, text, page, tab_id)


# ---------- check ----------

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
            if tid != "appr" and len(gate_lines) != 1:
                errs.append("%s: the At a glance needs exactly one '**Gate:** ...' line (found %d)" % (label, len(gate_lines)))
            glance_text = "\n".join(tab["glance"])
            report_text = "\n".join(tab["report"] or [])
            if tid == "design" and not (tab["status"] or "").lower().startswith("n/a"):
                if not re.search(r"<svg|<img|!\[|class=\"hero\"", glance_text):
                    warns.append("Design: the At a glance has no hero visual (inline SVG or an image); add one, or N/A with a reason")
                if "wireframe" not in report_text.lower():
                    warns.append("Design: the detailed report has no Wireframe section (frontend or fullstack: add one; other features: 'Wireframe: N/A' with the reason)")
            if re.search(r"\bQ\d+\.", report_text) and "questions" not in glance_text:
                warns.append("%s: open questions (Q1, ...) are in the report but not in the At a glance" % label)
        svgs = len(re.findall(r"<svg\b", "\n".join(t["lines"])))
        if svgs > len(re.findall(r"Text equivalent", "\n".join(t["lines"]), re.I)):
            warns.append("%s: a diagram has no 'Text equivalent' paragraph" % label)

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


# ---------- main ----------

def take_option(args, name):
    if name not in args:
        return None
    i = args.index(name)
    if i + 1 >= len(args):
        raise ValueError("%s needs a value" % name)
    value = args[i + 1]
    del args[i:i + 2]
    return value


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
    tab_id = TABS.get(args[1].lower())
    if tab_id is None:
        return fail("unknown tab %s (use one of: %s)" % (args[1], ", ".join(REQUIRED_TABS)))
    try:
        _, lines = split_frontmatter(text)
    except ValueError as exc:
        return fail(str(exc))
    found =[t for t in split_tabs(lines) if t["id"] == tab_id]
    if not found:
        return fail("%s has no '## %s' section" % (page, TAB_NAMES[tab_id]))
    tab = split_tab(found[0]["lines"])
    title = page_title(lines) or page.stem
    try:
        if fmt == "md":
            emit(markdown_view(title, str(page), tab_id, tab))
            return 0
        fragment = html_fragment(title, str(page), tab_id, tab, page.resolve().parent)
    except ValueError as exc:
        return fail(str(exc))
    if out_file:
        Path(out_file).write_text(fragment, encoding="utf-8")
        print(Path(out_file).resolve())
        return 0
    emit(fragment)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
