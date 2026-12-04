#!/usr/bin/env python3
"""Screenshot one wireframe HTML file to a PNG with a headless browser (standard library only).

  wire_png.py SOURCE.html OUT.png [--width 390] [--height 844]

The source is a self-contained HTML file (no remote assets). The PNG is what the Markdown page embeds with
![alt](assets/<feature>/<name>.png). Browser: $SDD_BROWSER if set (one of the names below), else the first of firefox, chromium,
chromium-browser, google-chrome found on PATH. Each run uses a fresh profile, so a browser that is already
open does not swallow the job.

Exit codes: 0 PNG written; 1 browser missing, failed, or wrote no file; 2 wrong usage.
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

CANDIDATES = ("firefox", "chromium", "chromium-browser", "google-chrome")
SHOT_TIMEOUT = 90     # seconds the browser may take
LOG_TAIL = 300        # characters of browser output shown on failure
DEFAULT_WIDTH = 390   # CSS pixels: a phone-sized frame
DEFAULT_HEIGHT = 844


def find_browser():
    env = os.environ.get("SDD_BROWSER")
    if env:  # only a known browser name, never an arbitrary path; the value passed on comes from CANDIDATES
        for name in CANDIDATES:
            if name == env:
                return shutil.which(name)
        return None
    for name in CANDIDATES:
        found = shutil.which(name)
        if found:
            return found
    return None


def shoot(browser: str, source: Path, out: Path, width: int, height: int) -> int:
    profile = tempfile.mkdtemp(prefix="sdd-wire-")
    url = source.resolve().as_uri()
    name = Path(browser).name
    if name.startswith("firefox"):
        cmd = [browser, "--headless", "--no-remote", "--profile", profile,
               "--window-size=%d,%d" % (width, height), "--screenshot", str(out), url]
    else:
        cmd = [browser, "--headless", "--hide-scrollbars", "--user-data-dir=" + profile,
               "--window-size=%d,%d" % (width, height), "--screenshot=" + str(out), url]
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            cmd.insert(2, "--no-sandbox")  # Chromium refuses to start as root with its sandbox on
    if out.exists():
        out.unlink()  # so a PNG left by an earlier run is never reported as this run's result
    try:
        proc = subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              timeout=SHOT_TIMEOUT, text=True, errors="replace", check=False)
    except subprocess.TimeoutExpired:
        print("wire_png: %s did not finish within %s s" % (name, SHOT_TIMEOUT), file=sys.stderr)
        return 1
    except OSError as exc:
        print("wire_png: could not start %s: %s" % (name, exc), file=sys.stderr)
        return 1
    finally:
        shutil.rmtree(profile, ignore_errors=True)
    if proc.returncode != 0 or not out.is_file() or out.stat().st_size == 0:
        print("wire_png: %s wrote no PNG (exit %d): %s" % (name, proc.returncode, proc.stdout.strip()[-LOG_TAIL:]),
              file=sys.stderr)
        return 1
    return 0


def main(argv) -> int:
    args = list(argv)
    size = {"--width": DEFAULT_WIDTH, "--height": DEFAULT_HEIGHT}
    for flag in list(size):
        if flag in args:
            i = args.index(flag)
            try:
                size[flag] = int(args[i + 1])
            except (IndexError, ValueError):
                print("wire_png: %s needs a whole number" % flag, file=sys.stderr)
                return 2
            if size[flag] <= 0:
                print("wire_png: %s must be positive" % flag, file=sys.stderr)
                return 2
            del args[i:i + 2]
    if len(args) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    source, out = Path(args[0]), Path(args[1])
    if not source.is_file():
        print("wire_png: %s not found" % source, file=sys.stderr)
        return 1
    browser = find_browser()
    if browser is None:
        print("wire_png: no browser found (install firefox or chromium; SDD_BROWSER may only name one of: %s)" % ", ".join(CANDIDATES), file=sys.stderr)
        return 1
    out.parent.mkdir(parents=True, exist_ok=True)
    rc = shoot(browser, source, out.resolve(), size["--width"], size["--height"])
    if rc == 0:
        print(out.resolve())
    return rc


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
