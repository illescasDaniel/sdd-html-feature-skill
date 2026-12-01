"""Offline checks for the spec index builder (stdlib unittest only)."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'skills' / 'sdd-html-feature-beta'
SCRIPT = SKILL / 'scripts' / 'sdd_index.py'
TEMPLATE = SKILL / 'templates' / 'feature.html'


def page(id_='SDD-001', status='in-progress', summary='Export rows as CSV', covers=(), extra='', title='CSV export'):
    tags = ''.join('<meta content="%s" name="sdd-covers">' % c for c in covers)  # content first: attribute order must not matter
    return ('<!doctype html><html><head><title>%s</title>'
            '<meta name="sdd-id" content="%s"><meta name="sdd-summary" content="%s">'
            '<meta name="sdd-status" content="%s"><meta name="sdd-updated" content="2026-12-01">%s%s'
            '</head><body><meta name="sdd-status" content="ignored-in-body"></body></html>'
            % (title, id_, summary, status, tags, extra))


class SpecIndexTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.sdd = self.root / 'sdd'
        self.sdd.mkdir()

    def put(self, name, html):
        (self.sdd / name).write_text(html, encoding='utf-8')

    def run_index(self, *args, cwd=None):
        return subprocess.run([sys.executable, '-I', str(SCRIPT), '--dir', str(self.sdd), *map(str, args)],
                              capture_output=True, text=True, cwd=cwd)

    def write_and_check(self):
        self.assertEqual(self.run_index('write').returncode, 0)
        return self.run_index('check')

    def index(self):
        return (self.sdd / 'INDEX.md').read_text(encoding='utf-8')

    def test_template_meta_is_valid(self):
        self.put('csv-export.html', TEMPLATE.read_text(encoding='utf-8'))
        r = self.write_and_check()
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn('0 error(s), 0 warning(s)', r.stdout)
        self.assertIn('SDD-001', self.index())

    def test_write_is_deterministic(self):
        self.put('b.html', page('SDD-002'))
        self.put('a.html', page('SDD-010', status='paused'))
        self.run_index('write')
        first = self.index()
        self.run_index('write')
        self.assertEqual(first, self.index())

    def test_groups_and_order(self):
        self.put('p.html', page('SDD-010', status='paused'))
        self.put('i.html', page('SDD-002'))
        self.put('d.html', page('SDD-003', status='done', covers=['src/']))
        self.put('x.html', page('SDD-004', status='dropped'))
        self.put('s.html', page('SDD-005', status='superseded', extra='<meta name="sdd-superseded-by" content="SDD-002">'))
        self.run_index('write')
        text = self.index()
        active = text.index('## Active')
        self.assertLess(active, text.index('SDD-002'))
        self.assertLess(text.index('SDD-002'), text.index('SDD-010'))   # numeric order, paused stays active
        self.assertLess(text.index('SDD-010'), text.index('## Done'))
        self.assertLess(text.index('## Done'), text.index('## Dropped and superseded'))
        self.assertIn('Superseded by SDD-002.', text)
        self.assertIn('Code: `src/`.', text)

    def test_check_fails_when_only_a_status_changed(self):
        self.put('a.html', page())
        self.assertEqual(self.write_and_check().returncode, 0)
        self.put('a.html', page(status='dropped'))
        r = self.run_index('check')
        self.assertEqual(r.returncode, 1)
        self.assertIn('INDEX.md is out of date', r.stdout)

    def test_missing_index_is_an_error(self):
        self.put('a.html', page())
        r = self.run_index('check')
        self.assertEqual(r.returncode, 1)
        self.assertIn('INDEX.md missing', r.stdout)

    def test_invalid_fields(self):
        cases = {
            'unknown status': (page(status='finished'), "sdd-status 'finished' is not one of"),
            'bad id': (page(id_='FEAT-1'), 'is not SDD-<number>'),
            'superseded no target': (page(status='superseded'), 'superseded but no sdd-superseded-by'),
            'unknown target': (page(status='superseded', extra='<meta name="sdd-superseded-by" content="SDD-099">'),
                               'is not a known sdd-id'),
            'missing summary': (page().replace('<meta name="sdd-summary" content="Export rows as CSV">', ''),
                                'missing sdd-summary'),
            'bad date': (page().replace('2026-12-01', '1 Dec'), 'is not a YYYY-MM-DD date'),
            'repeated tag': (page(extra='<meta name="sdd-status" content="done">'), 'sdd-status appears more than once'),
        }
        for name, (html, message) in cases.items():
            with self.subTest(name):
                self.put('a.html', html)
                r = self.write_and_check()
                self.assertEqual(r.returncode, 1, r.stdout)
                self.assertIn(message, r.stdout)

    def test_duplicate_id(self):
        self.put('a.html', page())
        self.put('b.html', page())
        r = self.write_and_check()
        self.assertEqual(r.returncode, 1)
        self.assertIn('duplicate sdd-id SDD-001: a.html, b.html', r.stdout)

    def test_page_without_meta_is_listed_and_warned(self):
        self.put('legacy.html', '<html><head><title>Old</title></head><body><div role="tabpanel" id="p-design"></div></body></html>')
        r = self.write_and_check()
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn('warning: legacy.html: no sdd-* meta tags', r.stdout)
        self.assertIn('## Missing or invalid metadata', self.index())
        self.assertIn('[legacy.html](legacy.html)', self.index())

    def test_done_covers_warnings(self):
        (self.root / 'src').mkdir()
        (self.root / 'src' / 'app.py').write_text('')
        self.put('a.html', page(status='done', covers=['src/app.py', 'lib/**']))
        self.put('b.html', page('SDD-002', status='done'))
        r = self.write_and_check()
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("sdd-covers 'lib/**' matches no file", r.stdout)
        self.assertNotIn("'src/app.py' matches no file", r.stdout)
        self.assertIn('b.html: done but no sdd-covers', r.stdout)

    def test_covers_glob_matching(self):
        self.put('a.html', page('SDD-001', covers=['src/export/']))
        self.put('b.html', page('SDD-002', covers=['**/test_*.py']))
        self.put('c.html', page('SDD-003', covers=['src/*.py']))
        cases = {
            'src/export/csv/writer.py': ['SDD-001'],
            'tests/unit/test_csv.py': ['SDD-002'],
            'test_top.py': ['SDD-002'],
            'src/main.py': ['SDD-003'],
            'src/export/x.py': ['SDD-001'],
            'docs/readme.md': [],
        }
        for path, expected in cases.items():
            with self.subTest(path):
                r = self.run_index('covers', path, cwd=self.root)
                found = sorted(line.split()[0] for line in r.stdout.splitlines() if line.startswith('SDD-'))
                self.assertEqual(found, expected, r.stdout)
        r = self.run_index('covers', './src/main.py', cwd=self.root)
        self.assertIn('SDD-003 c.html [in-progress]', r.stdout)

    def test_markdown_spec_frontmatter(self):
        (self.sdd / 'export').mkdir()
        (self.sdd / 'export' / 'SPEC.md').write_text(
            '---\nsdd-id: SDD-002\nsdd-summary: "Markdown spec: CSV export"\nsdd-status: done\n'
            'sdd-updated: 2026-12-01\nsdd-covers:\n  - src/\n  - "tests/*.py"\n---\n\n# CSV export (legacy)\n', encoding='utf-8')
        (self.root / 'src').mkdir()
        (self.root / 'src' / 'a.py').write_text('')
        (self.root / 'tests').mkdir()
        (self.root / 'tests' / 'b.py').write_text('')
        self.put('a.html', page())
        r = self.write_and_check()
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn('0 warning(s)', r.stdout)
        self.assertIn('- SDD-002 [CSV export (legacy)](export/SPEC.md) · done · 2026-12-01: Markdown spec: CSV export. '
                      'Code: `src/`, `tests/*.py`.', self.index())
        r = self.run_index('covers', 'tests/b.py', cwd=self.root)
        self.assertIn('SDD-002 export/SPEC.md [done]', r.stdout)

    def test_markdown_spec_inline_list_and_bad_status(self):
        (self.sdd / 'x').mkdir()
        (self.sdd / 'x' / 'SPEC.md').write_text('---\nsdd-id: SDD-003\nsdd-summary: s\nsdd-status: shipped\n'
                                                'sdd-updated: 2026-12-01\nsdd-covers: [a/, b/]\n---\n# X\n', encoding='utf-8')
        r = self.write_and_check()
        self.assertEqual(r.returncode, 1)
        self.assertIn("sdd-status 'shipped' is not one of", r.stdout)

    def test_skips_previews_and_notes_but_flags_bare_spec(self):
        (self.sdd / 'design' / 'f').mkdir(parents=True)
        (self.sdd / 'design' / 'f' / 'preview.html').write_text('<html><body>preview</body></html>', encoding='utf-8')
        (self.sdd / 'design' / 'f' / 'DESIGN.md').write_text('# Design\n', encoding='utf-8')
        (self.sdd / 'old').mkdir()
        (self.sdd / 'old' / 'SPEC.md').write_text('# Old spec\n', encoding='utf-8')
        self.put('a.html', page())
        r = self.write_and_check()
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertNotIn('preview.html', r.stdout + self.index())
        self.assertNotIn('DESIGN.md', r.stdout + self.index())
        self.assertIn('old/SPEC.md: no sdd-* frontmatter', r.stdout)
        self.assertIn('[old/SPEC.md](old/SPEC.md)', self.index())

    def test_default_dir_falls_back_to_specs(self):
        specs = self.root / 'specs'
        specs.mkdir()
        (specs / 'f').mkdir()
        (specs / 'f' / 'SPEC.md').write_text('---\nsdd-id: SDD-001\nsdd-summary: s\nsdd-status: in-progress\n'
                                              'sdd-updated: 2026-12-01\n---\n# F\n', encoding='utf-8')
        self.sdd.rmdir()
        r = subprocess.run([sys.executable, '-I', str(SCRIPT), 'write'], capture_output=True, text=True, cwd=self.root)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('SDD-001 [F](f/SPEC.md)', (specs / 'INDEX.md').read_text(encoding='utf-8'))

    def test_title_prefers_h1_and_dot_folders_are_searched(self):
        (self.root / '.github' / 'workflows').mkdir(parents=True)
        (self.root / '.github' / 'workflows' / 'ci.yml').write_text('')
        self.put('a.html', page(status='done', covers=['.github/workflows/**']).replace('<body>', '<body><h1>Real <em>title</em></h1>'))
        r = self.write_and_check()
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertNotIn('matches no file', r.stdout)
        self.assertIn('[Real title](a.html)', self.index())

    def test_next_id(self):
        self.assertEqual(self.run_index('next-id').stdout.strip(), 'SDD-001')
        self.put('a.html', page('SDD-007'))
        self.assertEqual(self.run_index('next-id').stdout.strip(), 'SDD-008')

    def test_usage_errors(self):
        self.assertEqual(self.run_index('covers').returncode, 2)
        r = subprocess.run([sys.executable, '-I', str(SCRIPT), '--dir', str(self.root / 'nope'), 'check'],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)


if __name__ == '__main__':
    unittest.main()
