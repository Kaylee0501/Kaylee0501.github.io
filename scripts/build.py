#!/usr/bin/env python3
"""Render editable YAML + Jinja templates into a portable static website."""
from __future__ import annotations

import argparse
from collections import Counter
from html.parser import HTMLParser
import os
from pathlib import Path
import re
import shutil
import tempfile
from urllib.parse import unquote, urlsplit

import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape
from markupsafe import Markup, escape

ROOT = Path(__file__).resolve().parents[1]
CONTENT_FILES = ('site', 'profile', 'news', 'publications', 'experience', 'honors', 'service', 'personal')
HOME_SECTIONS = {'news', 'publications', 'experience', 'honors-service'}
OUTPUT_MARKER = '.generated-site'


class UniqueKeysLoader(yaml.SafeLoader):
    """Reject duplicate YAML keys, which otherwise silently replace content."""


def unique_mapping(loader, node, deep=False):
    result = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in result:
            raise ValueError(f'Duplicate YAML key {key!r} on line {key_node.start_mark.line + 1}')
        result[key] = loader.construct_object(value_node, deep=deep)
    return result


UniqueKeysLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, unique_mapping)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load_content(root=ROOT):
    content = {}
    for name in CONTENT_FILES:
        path = root / 'content' / f'{name}.yaml'
        try:
            content[name] = yaml.load(path.read_text(encoding='utf-8'), Loader=UniqueKeysLoader)
        except (yaml.YAMLError, ValueError) as error:
            raise ValueError(f'{path.name}: {error}') from error
    return content


def prepare_content(content):
    """Validate shared data before rendering any page."""
    site = content['site']
    papers = content['publications']
    require(isinstance(papers, list), 'publications.yaml must contain a list of papers')
    ids = [p['id'] for p in papers]
    duplicates = [key for key, count in Counter(ids).items() if count > 1]
    require(not duplicates, f'Duplicate publication IDs: {duplicates}')
    for paper in papers:
        require(re.fullmatch(r'[a-z][a-z0-9-]*', paper['id']), f'Invalid publication ID: {paper["id"]}')
        require(type(paper['year']) is int, f'{paper["id"]}: year must be an integer')
        for field in ('title', 'authors', 'venue'):
            require(isinstance(paper.get(field), str) and paper[field].strip(), f'{paper["id"]}: missing {field}')
        paper.setdefault('badge', '')
        paper.setdefault('links', [])
        paper.setdefault('image', '')
        paper.setdefault('image_alt', '')
        paper['paper_url'] = next((link['url'] for link in paper['links'] if link['label'] == 'Paper'), '')
    by_id = {p['id']: p for p in papers}
    selected_ids = site['selected_publications']
    require(len(selected_ids) == len(set(selected_ids)), 'site.yaml: selected_publications contains duplicates')
    for ident in selected_ids:
        require(ident in by_id, f'site.yaml: unknown selected publication {ident!r}')
        require(by_id[ident].get('summary'), f'{ident}: selected papers need summary')
        if by_id[ident].get('image'):
            require(by_id[ident].get('image_alt'), f'{ident}: selected papers with an image need image_alt')
    require(type(site['news_limit']) is int and site['news_limit'] >= 0, 'site.yaml: news_limit must be a nonnegative integer')
    sections = site['home_sections']
    require(len(sections) == len(set(sections)), 'site.yaml: home_sections contains duplicates')
    require(set(sections) <= HOME_SECTIONS, f'site.yaml: available sections are {sorted(HOME_SECTIONS)}')
    require(urlsplit(site['url']).scheme == 'https', 'site.yaml: url must be an absolute https URL')
    for item in content['news']:
        require(isinstance(item['date'], str) and re.fullmatch(r'\d{4}(?:-\d{2}(?:-\d{2})?)?', item['date']), 'news.yaml: quote dates, e.g. date: "2026-12"')
    content['selected'] = [by_id[ident] for ident in selected_ids]
    years = sorted({p['year'] for p in papers}, reverse=True)
    content['publication_years'] = {year: [p for p in papers if p['year'] == year] for year in years}
    content['scholar_url'] = next(link['url'] for link in content['profile']['links'] if link['label'] == 'Google Scholar')
    return content


def author_names(value, own_name):
    names = []
    for author in value.split(','):
        author = author.strip()
        escaped = escape(author)
        names.append(Markup('<strong>') + escaped + Markup('</strong>') if author.rstrip('*') == own_name else escaped)
    return Markup(', ').join(names)


class DocumentLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.ids = [], []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.append(attrs['id'])
        for key in ('href', 'src'):
            if key in attrs:
                self.links.append(attrs[key])


def check_output(output):
    """Catch broken local image, PDF, navigation, and fragment links."""
    documents = {}
    for path in output.rglob('*.html'):
        doc = DocumentLinks()
        doc.feed(path.read_text(encoding='utf-8'))
        require(len(doc.ids) == len(set(doc.ids)), f'{path.name}: duplicate HTML IDs')
        documents[path.resolve()] = doc
    for path, doc in documents.items():
        for link in doc.links:
            parts = urlsplit(link)
            if parts.scheme or parts.netloc:
                require(parts.scheme in ('https', 'http', 'mailto', 'tel'), f'{path.name}: unsupported link scheme {link}')
                continue
            target = (path.parent / unquote(parts.path)).resolve() if parts.path else path
            require(target.is_relative_to(output.resolve()), f'{path.name}: link escapes site: {link}')
            if target.is_dir():
                target /= 'index.html'
            require(target.exists(), f'{path.name}: missing local resource: {link}')
            if parts.fragment and target in documents:
                require(unquote(parts.fragment) in documents[target].ids, f'{path.name}: missing anchor: {link}')


def render_site(root, destination):
    data = prepare_content(load_content(root))
    environment = Environment(loader=FileSystemLoader(root / 'templates'), autoescape=select_autoescape(['html']), undefined=StrictUndefined, trim_blocks=True, lstrip_blocks=True, keep_trailing_newline=True)
    environment.filters['author_names'] = lambda value: author_names(value, data['profile']['name'])
    shutil.copytree(root / 'assets', destination / 'assets')
    if (root / 'static').exists():
        shutil.copytree(root / 'static', destination, dirs_exist_ok=True)
    # Retain the historical CV link without maintaining a second source PDF.
    (destination / 'files').mkdir(exist_ok=True)
    shutil.copy2(root / data['profile']['cv'], destination / 'files/CV_Xintong_Li.pdf')
    routes = [('index.html', 'home'), ('publications.html', 'publications'), ('personal.html', 'personal'), ('publications/index.html', 'publications'), ('personal/index.html', 'personal'), ('about/index.html', 'home'), ('about.html', 'home')]
    for filename, page in routes:
        prefix = '../' * (len(Path(filename).parts) - 1)

        def relative_url(value):
            return value if urlsplit(value).scheme or value.startswith(('#', '//')) else prefix + value

        canonical = data['site']['url'].rstrip('/') + ('/' if page == 'home' else f'/{page}.html')
        title = data['site']['title'] if page == 'home' else f'{page.title()} | {data["profile"]["name"]}'
        description = data['site']['description'] if page == 'home' else (f'Publications by {data["profile"]["name"]}, grouped by year.' if page == 'publications' else 'Outside research: ' + data['personal']['paragraphs'][0])
        rendered = environment.get_template(f'pages/{page}.html').render(**data, page=page, page_title=title, page_description=description, canonical=canonical, url=relative_url)
        target = destination / filename
        target.parent.mkdir(exist_ok=True, parents=True)
        target.write_text(rendered, encoding='utf-8')
    (destination / '.nojekyll').touch()
    (destination / OUTPUT_MARKER).write_text('Generated website; edit content/, templates/, and assets/.\n')
    check_output(destination)


def build(root=ROOT, output=None):
    root = Path(root).resolve()
    output = Path(output).resolve() if output else root / '_site'
    require(output != root and not root.is_relative_to(output), 'Output cannot replace the source directory or its parents')
    require(not output.exists() or (output / OUTPUT_MARKER).exists() or not any(output.iterdir()), 'Refusing to replace an unmarked, nonempty output directory')
    output.parent.mkdir(exist_ok=True, parents=True)
    # Render and validate separately; a typo never overwrites the last good preview.
    with tempfile.TemporaryDirectory(prefix='.site-build-', dir=output.parent) as temporary:
        staged = Path(temporary) / 'site'
        staged.mkdir()
        render_site(root, staged)
        previous = Path(temporary) / 'previous'
        if output.exists():
            output.rename(previous)
        try:
            staged.rename(output)
        except OSError:
            if previous.exists():
                previous.rename(output)
            raise
    return output


def export_preview(output, target):
    """Optional convenience HTML outside the repo; it is never the source of truth."""
    target = Path(target).resolve()
    prefix = Path(os.path.relpath(output, target.parent)).as_posix() + '/'

    def replace(match):
        attr, value = match.groups()
        if not urlsplit(value).scheme and not value.startswith(('#', '//')):
            value = prefix + value
        return f'{attr}="{value}"'

    source = (output / 'index.html').read_text(encoding='utf-8')
    target.write_text(re.sub(r'(href|src)="([^"]+)"', replace, source), encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--preview-file', type=Path)
    args = parser.parse_args()
    try:
        output = build(output=args.output)
        if args.preview_file:
            export_preview(output, args.preview_file)
    except (ValueError, KeyError, OSError, yaml.YAMLError) as error:
        parser.exit(1, f'Build failed: {error}\n')
    print(f'Built and checked {output}')


if __name__ == '__main__':
    main()
