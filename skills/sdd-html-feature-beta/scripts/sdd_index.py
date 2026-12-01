#!/usr/bin/env python3
"""Index the specs of a project (HTML feature pages or Markdown SPEC.md) and check their lifecycle metadata (standard library only).

usage: sdd_index.py [--dir DIR] [--root ROOT] write         regenerate DIR/INDEX.md from the pages' sdd-* meta tags
       sdd_index.py [--dir DIR] [--root ROOT] check         report errors (exit 1) and warnings; fails if INDEX.md is out of date
       sdd_index.py [--dir DIR] [--root ROOT] covers PATH.. list the specs whose sdd-covers match these files
       sdd_index.py [--dir DIR] next-id                     print the next free SDD-n id

DIR: the folder holding the specs (default: sdd if it exists, else specs). ROOT: the folder that sdd-covers paths are
relative to (default: the parent of DIR). A spec is an HTML feature page (one with tab panels or sdd-* meta tags) or a
Markdown SPEC.md (or any .md with sdd-* frontmatter) anywhere under DIR; other files (previews, design notes) are skipped.

An HTML page carries, in <head>:
  <meta name="sdd-id" content="SDD-001">                       stable id; never reuse or change it
  <meta name="sdd-summary" content="one line">                 becomes the index line
  <meta name="sdd-status" content="in-progress">               in-progress | paused | done | dropped | superseded
  <meta name="sdd-updated" content="2026-12-01">               date of the last status or content change
  <meta name="sdd-covers" content="src/export/**">             one tag per file, folder or glob (optional before architecture)
  <meta name="sdd-superseded-by" content="SDD-004">            only with status superseded
A Markdown spec carries the same keys as YAML frontmatter (sdd-covers as a list):
  ---
  sdd-id: SDD-001
  sdd-status: done
  sdd-covers: [src/export/**, tests/test_export.py]
  ---
"""
import argparse
import os
import re
import sys
from html import unescape
from html.parser import HTMLParser
from pathlib import Path

STATUSES = ("in-progress", "paused", "done", "dropped", "superseded")
REQUIRED = ("sdd-id", "sdd-summary", "sdd-status", "sdd-updated")
GROUPS = (("Active (in progress, paused)", ("in-progress", "paused")),
          ("Done", ("done",)),
          ("Dropped and superseded", ("dropped", "superseded")))
RULE = ("What to follow when changing code: **in-progress** = the spec (work through its gates) · "
        "**paused** = the code; resume the plan only when the user says so · **done** = the code; the spec is history, "
        "never change code back to match it · **dropped** = the code; ignore the spec · "
        "**superseded** = the newer spec it names.")
ID_PREFIX = "SDD-"
ID_DIGITS = 3
PRUNE = {".git", ".hg", ".svn", ".venv", ".cache", "node_modules", "vendor", "dist", "build", "target", "venv", ".venv", "__pycache__", "site-packages"}


class HeadMeta(HTMLParser):
    """Collects <title> and every <meta name="sdd-*" content="..."> in the page, in any attribute order."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.meta, self.title, self._in_title = {}, "", False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "meta" and (a.get("name") or "").lower().startswith("sdd-"):
            self.meta.setdefault(a["name"].lower(), []).append((a.get("content") or "").strip())
        elif tag == "title":
            self._in_title = True

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data


def html_meta(text):
    end = re.search(r"</head\s*>", text, re.I)
    p = HeadMeta()
    p.feed(text[:end.start()] if end else text)
    p.close()
    h1 = re.search(r"<h1\b[^>]*>(.*?)</h1\s*>", text, re.I | re.S)
    title = re.sub(r"<[^>]+>", "", h1.group(1)) if h1 else p.title
    return p.meta, re.sub(r"\s+", " ", unescape(title)).strip()


def unquote(v):
    v = v.strip()
    return v[1:-1] if len(v) > 1 and v[0] == v[-1] and v[0] in "\"'" else v


def md_meta(text):
    """sdd-* keys of a YAML frontmatter block (scalars, [a, b] lists and '- item' block lists), and the first # heading."""
    meta, key = {}, None
    fm = re.match(r"---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|$)", text, re.S)
    for line in (fm.group(1).splitlines() if fm else []):
        item = re.match(r"\s+-\s+(.*)$", line)
        if item and key:
            meta.setdefault(key, []).append(unquote(item.group(1)))
            continue
        kv = re.match(r"([A-Za-z][\w-]*):\s*(.*?)\s*$", line)
        key = kv.group(1).lower() if kv and kv.group(1).lower().startswith("sdd-") else None
        if not key:
            continue
        val = re.sub(r"\s+#.*$", "", kv.group(2))
        if val.startswith("[") and val.endswith("]"):
            meta[key] = meta.get(key, []) + [unquote(v) for v in val[1:-1].split(",") if v.strip()]
        elif val:
            meta.setdefault(key, []).append(unquote(val))
    body = text[fm.end():] if fm else text
    title = re.search(r"^#\s+(.+?)\s*#*\s*$", body, re.M)
    return meta, (title.group(1) if title else "")


def read_spec(path):
    text = path.read_text(encoding="utf-8", errors="replace")
    meta, title = html_meta(text) if path.suffix == ".html" else md_meta(text)
    one = {k: v[0] for k, v in meta.items() if k != "sdd-covers"}
    one["covers"] = [c for c in meta.get("sdd-covers", []) if c]
    one["title"] = title or path.stem
    one["_dupes"] = sorted(k for k, v in meta.items() if k != "sdd-covers" and len(v) > 1)
    one["_any"] = bool(meta)
    one["_page"] = path.suffix != ".html" or bool(meta) or 'role="tabpanel"' in text
    return one


def pages(sdd):
    found = []
    for p in sorted(sdd.rglob("*")):
        if not p.is_file() or p.suffix not in (".html", ".md") or p.name == "INDEX.md":
            continue
        m = read_spec(p)
        if p.suffix == ".md" and p.name != "SPEC.md" and not m["_any"]:
            continue
        if m["_page"]:
            found.append((p, m))
    return found


def entry(sdd, path, m):
    link = path.relative_to(sdd).as_posix()
    code = (" Code: " + ", ".join("`%s`" % c for c in m["covers"]) + ".") if m["covers"] else ""
    sup = (" Superseded by %s." % m["sdd-superseded-by"]) if m.get("sdd-superseded-by") else ""
    return "- %s [%s](%s) · %s · %s: %s%s%s" % (m.get("sdd-id"), m["title"], link, m.get("sdd-status"),
                                               m.get("sdd-updated"), sentence(m.get("sdd-summary")), sup, code)


def sentence(s):
    s = (s or "").strip()
    return s if not s or s[-1] in ".!?" else s + "."


def render(sdd):
    items = pages(sdd)
    out = ["# Spec index", "",
           "Generated by sdd_index.py from each spec's `sdd-*` fields; do not edit by hand. "
           "Each spec stays the source of truth.", "", RULE, ""]
    known = [(p, m) for p, m in items if m.get("sdd-id") and m.get("sdd-status") in STATUSES]
    for title, statuses in GROUPS:
        rows = sorted((pm for pm in known if pm[1]["sdd-status"] in statuses), key=lambda pm: id_key(pm[1]["sdd-id"]))
        if rows:
            out += ["## " + title, *(entry(sdd, p, m) for p, m in rows), ""]
    rest = [p for p, m in items if (p, m) not in known]
    if rest:
        out += ["## Missing or invalid metadata (status unknown: ask before relying on these)",
                *("- [%s](%s)" % (p.relative_to(sdd).as_posix(), p.relative_to(sdd).as_posix()) for p in rest), ""]
    if not items:
        out += ["No feature pages yet.", ""]
    return "\n".join(out).rstrip() + "\n"


def id_key(i):
    m = re.fullmatch(r"SDD-(\d+)", i or "")
    return (0, int(m.group(1)), "") if m else (1, 0, i or "")


def glob_re(pattern):
    pattern = pattern.strip()
    pattern = pattern[2:] if pattern.startswith("./") else pattern
    if pattern.endswith("/"):
        pattern += "**"
    out, i = "", 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out, i = out + "(?:.*/)?", i + 3
        elif pattern.startswith("**", i):
            out, i = out + ".*", i + 2
        elif pattern[i] == "*":
            out, i = out + "[^/]*", i + 1
        elif pattern[i] == "?":
            out, i = out + "[^/]", i + 1
        else:
            out, i = out + re.escape(pattern[i]), i + 1
    return re.compile(out + "(?:/.*)?$")


def repo_files(root):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in PRUNE)
        for name in filenames:
            yield (Path(dirpath) / name).relative_to(root).as_posix()


def check(sdd, root):
    errors, warnings, ids = [], [], {}
    items = pages(sdd)
    files = None
    for p, m in items:
        rel = p.relative_to(sdd).as_posix()
        if not m["_any"]:
            warnings.append("%s: no sdd-* %s (older spec?); listed as status unknown" % (rel, "meta tags" if p.suffix == ".html" else "frontmatter"))
            continue
        for k in REQUIRED:
            if not m.get(k):
                errors.append("%s: missing %s" % (rel, k))
        for k in m["_dupes"]:
            errors.append("%s: %s appears more than once" % (rel, k))
        if m.get("sdd-id"):
            if not re.fullmatch(r"SDD-\d+", m["sdd-id"]):
                errors.append("%s: sdd-id %s is not SDD-<number>" % (rel, m["sdd-id"]))
            ids.setdefault(m["sdd-id"], []).append(rel)
        st = m.get("sdd-status")
        if st and st not in STATUSES:
            errors.append("%s: sdd-status %r is not one of %s" % (rel, st, ", ".join(STATUSES)))
        if m.get("sdd-updated") and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", m["sdd-updated"]):
            errors.append("%s: sdd-updated %r is not a YYYY-MM-DD date" % (rel, m["sdd-updated"]))
        if st == "superseded" and not m.get("sdd-superseded-by"):
            errors.append("%s: superseded but no sdd-superseded-by" % rel)
        if m.get("sdd-superseded-by") and st != "superseded":
            warnings.append("%s: has sdd-superseded-by but status is %s" % (rel, st))
        if st == "done":
            if not m["covers"]:
                warnings.append("%s: done but no sdd-covers; agents cannot find it from the code" % rel)
            else:
                files = list(repo_files(root)) if files is None else files
                for c in m["covers"]:
                    rx = glob_re(c)
                    if not any(rx.match(f) for f in files):
                        warnings.append("%s: sdd-covers %r matches no file under %s" % (rel, c, root))
    for p, m in items:
        ref = m.get("sdd-superseded-by")
        if ref and ref not in ids:
            errors.append("%s: sdd-superseded-by %s is not a known sdd-id" % (p.relative_to(sdd).as_posix(), ref))
        elif ref and ref == m.get("sdd-id"):
            errors.append("%s: superseded by itself" % p.relative_to(sdd).as_posix())
    for i, where in sorted(ids.items()):
        if len(where) > 1:
            errors.append("duplicate sdd-id %s: %s" % (i, ", ".join(where)))
    index = sdd / "INDEX.md"
    if not index.exists():
        errors.append("INDEX.md missing: run sdd_index.py write")
    elif index.read_text(encoding="utf-8") != render(sdd):
        errors.append("INDEX.md is out of date: run sdd_index.py write")
    for e in errors:
        print("error: " + e)
    for w in warnings:
        print("warning: " + w)
    print("%s: %d page(s), %d error(s), %d warning(s)" % (sdd, len(items), len(errors), len(warnings)))
    return 1 if errors else 0


def covers(sdd, root, paths):
    root = root.resolve()
    rels = []
    for raw in paths:
        p = Path(raw).resolve()
        try:
            rels.append(p.relative_to(root).as_posix())
        except ValueError:
            rels.append(raw[2:] if raw.startswith("./") else raw)
    found = 0
    for p, m in pages(sdd):
        pats = [glob_re(c) for c in m["covers"]]
        if any(rx.match(r) for r in rels for rx in pats):
            found += 1
            print("%s %s [%s]: %s" % (m.get("sdd-id"), p.relative_to(sdd).as_posix(), m.get("sdd-status"), m.get("sdd-summary")))
    if not found:
        print("no spec covers these paths")


def next_id(sdd):
    nums = [int(m["sdd-id"][len(ID_PREFIX):]) for _, m in pages(sdd) if re.fullmatch(r"SDD-\d+", m.get("sdd-id") or "")]
    print("%s%0*d" % (ID_PREFIX, ID_DIGITS, max(nums, default=0) + 1))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", help="folder with the specs (default: sdd if it exists, else specs)")
    ap.add_argument("--root", help="folder sdd-covers paths are relative to (default: parent of --dir)")
    ap.add_argument("command", choices=["write", "check", "covers", "next-id"])
    ap.add_argument("paths", nargs="*")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    sdd = Path(a.dir) if a.dir else (Path("sdd") if Path("sdd").is_dir() else Path("specs"))
    if not sdd.is_dir():
        print("no spec folder at %s (pass --dir)" % sdd, file=sys.stderr)
        return 1
    root = Path(a.root) if a.root else sdd.resolve().parent
    if a.command == "write":
        (sdd / "INDEX.md").write_text(render(sdd), encoding="utf-8")
        print("wrote %s: %d page(s)" % (sdd / "INDEX.md", len(pages(sdd))))
        return 0
    if a.command == "check":
        return check(sdd, root)
    if a.command == "covers":
        if not a.paths:
            ap.error("covers needs one or more paths")
        covers(sdd, root, a.paths)
        return 0
    next_id(sdd)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
