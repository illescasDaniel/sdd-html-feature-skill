"""Offline checks for the experimental Markdown feature renderer and wireframe helper (stdlib unittest only)."""
import base64
import contextlib
import importlib.util
import io
import os
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Optional

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'skills' / 'sdd-html-feature-beta-md'
MD_VIEW = SKILL / 'scripts' / 'md_view.py'
WIRE_PNG = SKILL / 'scripts' / 'wire_png.py'
TEMPLATE = SKILL / 'assets' / 'feature.md'
TEMPLATE_ASSETS = SKILL / 'assets'


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


sys.path.insert(0, str(SKILL / 'scripts'))  # md_view imports its renderer from the same folder
import md_render as render  # noqa: E402
md = load('md_view', MD_VIEW)
wire = load('wire_png', WIRE_PNG)


def make_project(tmp: Path, md_text: Optional[str] = None) -> Path:
    """A sdd/ folder with the template (or given text) and the template's assets."""
    sdd = tmp / 'sdd'
    (sdd / 'assets').mkdir(parents=True, exist_ok=True)
    shutil.copytree(TEMPLATE_ASSETS / 'csv-export', sdd / 'assets' / 'csv-export', dirs_exist_ok=True)
    page = sdd / 'csv-export.md'
    text = md_text if md_text is not None else TEMPLATE.read_text(encoding='utf-8')
    # the template's image path is relative to the template; the page reads it from sdd/assets/<feature>/
    page.write_text(text.replace('](csv-export/', '](assets/csv-export/'), encoding='utf-8')
    return page


def run_cli(argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            rc = md.main(argv)
        except SystemExit as exc:  # pragma: no cover - argparse-style exits are not used
            rc = exc.code
    return rc, out.getvalue(), err.getvalue()


class LintTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='md-view-test-'))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def check(self, text=None):
        page = make_project(self.tmp, text)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = md.check(page, page.read_text(encoding='utf-8'))
        return rc, out.getvalue()

    def test_template_passes_with_its_assets(self):
        rc, out = self.check()
        self.assertEqual(rc, 0, out)
        self.assertIn('0 error(s)', out)

    def test_missing_gate_is_an_error(self):
        text = TEMPLATE.read_text(encoding='utf-8').replace('**Gate:** Reply **design approved**', 'Reply design approved')
        rc, out = self.check(text)
        self.assertEqual(rc, 1)
        self.assertIn('exactly one', out)

    def test_missing_tab_is_an_error(self):
        text = TEMPLATE.read_text(encoding='utf-8').split('## Build')[0]
        rc, out = self.check(text)
        self.assertEqual(rc, 1)
        self.assertIn('required tab Build is missing', out)

    def test_missing_status_and_remote_image_are_errors(self):
        text = TEMPLATE.read_text(encoding='utf-8').replace('> status: awaiting approval', '')
        text += '\n![remote](https://example.com/x.png)\n'
        rc, out = self.check(text)
        self.assertEqual(rc, 1)
        self.assertIn('no status line', out)
        self.assertIn('remote asset', out)

    def test_missing_local_image_is_an_error(self):
        text = TEMPLATE.read_text(encoding='utf-8') + '\n![gone](assets/csv-export/missing.png)\n'
        rc, out = self.check(text)
        self.assertEqual(rc, 1)
        self.assertIn('missing.png not found', out)

    def test_script_is_an_error_but_inside_code_is_not(self):
        text = TEMPLATE.read_text(encoding='utf-8')
        rc, _ = self.check(text + '\n<script>alert(1)</script>\n')
        self.assertEqual(rc, 1)
        rc, out = self.check(text + '\n```html\n<script>alert(1)</script>\n```\n')
        self.assertEqual(rc, 0, out)


class RenderTests(unittest.TestCase):
    def test_lists_nest_and_tables_render(self):
        html = render.md_to_html(['- one', '  - nested', '- two', '', '| A | B |', '|---|---|', '| 1 | 2 |'])
        self.assertIn('<ul><li>one<ul><li>nested</li></ul></li><li>two</li></ul>', html)
        self.assertIn('<th>A</th>', html)
        self.assertIn('<td>2</td>', html)

    def test_text_is_escaped_but_allowed_inline_tags_pass(self):
        html = render.md_to_html(['a <b>bold</b> & <script>x</script> `code <tag>` **strong**'])
        self.assertIn('<b>bold</b>', html)
        self.assertIn('&amp;', html)
        self.assertIn('&lt;script&gt;', html)
        self.assertIn('<code>code &lt;tag&gt;</code>', html)
        self.assertIn('<strong>strong</strong>', html)

    def test_raw_svg_block_passes_through(self):
        svg = ['<svg class="dg" viewBox="0 0 10 10"><rect class="n" x="0" y="0" width="5" height="5"/></svg>']
        self.assertIn(svg[0], render.md_to_html(svg))

    def test_gate_paragraph_gets_its_class(self):
        self.assertIn('class="note gate"', render.md_to_html(['**Gate:** Reply **design approved**.']))

    def test_markdown_view_replaces_visuals_and_keeps_details_text(self):
        lines = ['Intro.', '', '<svg viewBox="0 0 1 1"></svg>', '', '<details class="questions" open>',
                 '<summary>Open questions</summary>', '', '**Q1.** Scope?', '', '</details>']
        text = "\n".join(render.strip_raw_html(lines))
        self.assertIn('Visual: open the page', text)
        self.assertIn('Open questions', text)
        self.assertIn('**Q1.** Scope?', text)
        self.assertNotIn('<svg', text)


class AssetTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='md-asset-test-'))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_local_png_is_embedded_as_data_uri(self):
        png = self.tmp / 'a.png'
        png.write_bytes(b'\x89PNG\r\n\x1a\nfake')
        out = render.embed_assets('<img alt="x" src="a.png">', self.tmp)
        expected = base64.b64encode(png.read_bytes()).decode('ascii')
        self.assertIn('src="data:image/png;base64,%s"' % expected, out)

    def test_remote_and_data_sources_are_left_alone(self):
        html = '<img src="https://example.com/a.png"><img src="data:image/png;base64,AAAA">'
        self.assertEqual(render.embed_assets(html, self.tmp), html)

    def test_missing_image_raises(self):
        with self.assertRaises(ValueError):
            render.embed_assets('<img src="nope.png">', self.tmp)


class CliTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='md-cli-test-'))
        self.page = make_project(self.tmp)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_html_fragment_has_glance_details_and_source(self):
        rc, out, _ = run_cli([str(self.page), 'design'])
        self.assertEqual(rc, 0)
        self.assertIn('<style>', out)
        self.assertIn('<section class="glance">', out)
        self.assertIn('<details class="report">', out)
        self.assertIn('chip wait', out)

    def test_over_limit_html_is_glance_only_with_a_warning(self):
        text = self.page.read_text(encoding='utf-8')
        self.assertIn('### Detailed report', text)
        self.page.write_text(text.replace('### Detailed report', '### Detailed report\n\n' + 'word ' * 4000 + '\n', 1),
                             encoding='utf-8')
        rc, out, err = run_cli([str(self.page), 'design'])
        self.assertEqual(rc, 0)
        self.assertIn('<section class="glance">', out)
        self.assertNotIn('<details class="report">', out)
        self.assertLessEqual(len(out.encode('utf-8')), 12000)
        self.assertIn('emitted the glance only', err)

    def test_md_format_is_glance_only(self):
        rc, out, err = run_cli([str(self.page), 'design', '--format', 'md'])
        self.assertEqual(rc, 0)
        self.assertIn('only for a host with no HTML renderer at all', err)
        self.assertNotIn('only for a host', out)
        self.assertIn('**Design tab: awaiting approval**', out)
        self.assertNotIn('<details', out)
        self.assertIn('**Gate:** Reply **design approved**', out)
        self.assertNotIn('<svg', out)

    def test_out_writes_a_file(self):
        target = self.tmp / 'out.html'
        rc, out, err = run_cli([str(self.page), 'design', '--out', str(target)])
        self.assertEqual(rc, 0)
        self.assertTrue(target.is_file())
        self.assertEqual(out.strip(), str(target.resolve()))
        self.assertIn('mcp__visualize__show_widget', err)
        self.assertIn('writing the file is not rendering', err)

    def test_usage_and_tab_errors(self):
        self.assertEqual(run_cli([])[0], 2)
        rc, _, err = run_cli([str(self.page), 'nonsense'])
        self.assertEqual(rc, 1)
        self.assertIn('unknown tab', err)


class WireframeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='md-wire-test-'))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_no_browser_is_reported(self):
        old = os.environ.get('SDD_BROWSER')
        os.environ['SDD_BROWSER'] = '/bin/sh'  # an arbitrary path is refused
        try:
            self.assertIsNone(wire.find_browser())
        finally:
            if old is None:
                del os.environ['SDD_BROWSER']
            else:
                os.environ['SDD_BROWSER'] = old

    @unittest.skipUnless(shutil.which('firefox') or shutil.which('chromium') or shutil.which('chromium-browser')
                         or shutil.which('google-chrome'), 'no headless browser installed')
    def test_real_screenshot_is_a_png(self):
        out = self.tmp / 'wf.png'
        with contextlib.redirect_stdout(io.StringIO()):
            rc = wire.main([str(TEMPLATE_ASSETS / 'csv-export' / 'wf-report.html'), str(out), '--width', '400', '--height', '300'])
        self.assertEqual(rc, 0)
        self.assertEqual(out.read_bytes()[:8], b'\x89PNG\r\n\x1a\n')


class HostRuleTests(unittest.TestCase):
    """A host with an HTML renderer must get the HTML view; the rule must survive any rewording."""
    RULE = ('a host with an HTML renderer (Claude desktop, T3 Code, Codex) always gets the HTML view, never Markdown. '
            'Check ToolSearch and the host instructions before deciding a host has none, call the renderer, and use '
            '`--format md` only on a host with no HTML renderer at all or after the renderer returned an error that '
            'you quote in chat.')

    @staticmethod
    def flat(path):
        return re.sub(r'\s+', ' ', path.read_text(encoding='utf-8'))

    def test_rule_is_in_every_doc_that_covers_rendering(self):
        for rel in ('SKILL.md', 'references/workflow.md', 'references/markdown-page.md'):
            with self.subTest(doc=rel):
                self.assertIn(self.RULE, self.flat(SKILL / rel))

    def test_gate_ends_with_a_render_call(self):
        text = self.flat(SKILL / 'SKILL.md')
        self.assertIn('Writing the `--out` file is not rendering', text)
        self.assertIn('a gate that ends with only a generated file and no render call', text)
        for renderer in ('mcp__visualize__show_widget', 'html_render', 'visualize{"path":"ABSOLUTE_PATH"}'):
            self.assertIn(renderer, text)

    def test_markdown_is_never_called_a_fallback(self):
        for path in [*SKILL.rglob('*.md'), *SKILL.rglob('*.py'), ROOT / 'README.md', ROOT / 'docs' / 'guide.md']:
            with self.subTest(path=path.name):
                self.assertNotIn('markdown fallback', self.flat(path).lower())


if __name__ == '__main__':
    unittest.main()
