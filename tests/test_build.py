"""Check the editing workflow: one source, consistent pages, safe failed builds."""
import copy
from pathlib import Path
import shutil
import tempfile
import unittest

import yaml

from scripts.build import ROOT, build, load_content, prepare_content


class WebsiteBuildTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / 'project'
        self.root.mkdir()
        for folder in ('content', 'templates', 'assets', 'static'):
            shutil.copytree(ROOT / folder, self.root / folder)

    def write_content(self, name, value):
        (self.root / 'content' / f'{name}.yaml').write_text(yaml.safe_dump(value, allow_unicode=True, sort_keys=False), encoding='utf-8')

    def test_site_and_historical_urls_are_generated(self):
        output = build(self.root)
        data = prepare_content(load_content(self.root))
        home = (output / 'index.html').read_text()
        publications = (output / 'publications.html').read_text()
        self.assertEqual(home.count('<article class="publication'), len(data['selected']))
        self.assertEqual(publications.count('<li id='), len(data['publications']))
        for page in ('about/index.html', 'about.html', 'personal/index.html', 'publications/index.html'):
            self.assertTrue((output / page).is_file())
        self.assertEqual((output / 'files/CV_Xintong_Li.pdf').read_bytes(), (self.root / data['profile']['cv']).read_bytes())
        self.assertNotIn('templates', [p.name for p in output.iterdir()])
        self.assertNotIn('content', [p.name for p in output.iterdir()])

    def test_add_paper_once_and_control_selected_order_and_news_count(self):
        data = load_content(self.root)
        selected = data['site']['selected_publications']
        example = next(p for p in data['publications'] if p['id'] == selected[0])
        added = copy.deepcopy(example)
        added.update(id='new-paper', title='New work & <details>', year=2027, authors='Xintong Li, New Collaborator')
        data['publications'].append(added)
        data['site']['selected_publications'] = ['new-paper', *reversed(selected)]
        data['site']['news_limit'] = 1
        self.write_content('publications', data['publications'])
        self.write_content('site', data['site'])
        output = build(self.root)
        for page in ('index.html', 'publications.html', 'publications/index.html'):
            content = (output / page).read_text()
            self.assertIn('New work &amp; &lt;details&gt;', content)
            self.assertIn('<strong>Xintong Li</strong>, New Collaborator', content)
        home = (output / 'index.html').read_text()
        self.assertLess(home.index('id="new-paper"'), home.index(f'id="{selected[-1]}"'))
        self.assertEqual(home.count('<time datetime='), 1)

    def test_missing_figure_keeps_last_good_build(self):
        output = build(self.root)
        previous = (output / 'index.html').read_bytes()
        data = load_content(self.root)
        paper = next(p for p in data['publications'] if p['id'] in data['site']['selected_publications'] and p.get('image'))
        paper['image'] = 'assets/images/publications/missing.png'
        self.write_content('publications', data['publications'])
        with self.assertRaisesRegex(ValueError, 'missing local resource'):
            build(self.root)
        self.assertEqual((output / 'index.html').read_bytes(), previous)

    def test_unknown_selected_id_is_actionable(self):
        data = load_content(self.root)
        data['site']['selected_publications'].append('typo-in-id')
        with self.assertRaisesRegex(ValueError, 'unknown selected publication.*typo-in-id'):
            prepare_content(data)

    def test_duplicate_yaml_keys_and_publication_ids_are_rejected(self):
        data = load_content(self.root)
        data['publications'].append(copy.deepcopy(data['publications'][0]))
        with self.assertRaisesRegex(ValueError, 'Duplicate publication IDs'):
            prepare_content(data)
        path = self.root / 'content/site.yaml'
        path.write_text(path.read_text() + '\nnews_limit: 2\n')
        with self.assertRaisesRegex(ValueError, 'site.yaml: Duplicate YAML key'):
            load_content(self.root)

    def test_rebuild_removes_stale_output_but_never_replaces_source(self):
        output = build(self.root)
        (output / 'old-page.html').write_text('obsolete')
        build(self.root)
        self.assertFalse((output / 'old-page.html').exists())
        with self.assertRaisesRegex(ValueError, 'Output cannot replace'):
            build(self.root, self.root)


if __name__ == '__main__':
    unittest.main()
