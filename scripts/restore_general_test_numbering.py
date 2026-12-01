"""Restore the catalogued General Test readers and print sheets from Word numbering."""
import argparse
from functools import lru_cache
from html import escape, unescape
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'public/materials/drive'
AUTOMATION_EXAM_ID = 'material-511b4a9da43a68'
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
PARAGRAPH = re.compile(r'<p\b[^>]*>.*?</p>', re.S)
NUMBER = re.compile(r'<span class="number">.*?</span>', re.S)
TAG = re.compile(r'<[^>]*>')


def test_pairs():
    return json.loads((ROOT / 'app/general-test-pairs.json').read_text())


def original_paragraphs(source):
    document = ET.fromstring(source.read('word/document.xml'))
    lists = ET.fromstring(source.read('word/numbering.xml'))
    definitions = {el.get(W + 'abstractNumId'): el for el in lists.findall(W + 'abstractNum')}
    instances = {el.get(W + 'numId'): el for el in lists.findall(W + 'num')}
    counters = {}
    paragraphs = []
    for p in document.find(W + 'body').iter(W + 'p'):
        text = ''.join('    ' if el.tag == W + 'tab' else (el.text or '')
                       for run in p.iter(W + 'r') for el in run if el.tag in (W + 't', W + 'tab'))
        marker = None
        num = p.find(f'{W}pPr/{W}numPr/{W}numId')
        if num is not None:
            num_id = num.get(W + 'val')
            level = p.find(f'{W}pPr/{W}numPr/{W}ilvl')
            ilvl = level.get(W + 'val') if level is not None else '0'
            instance = instances[num_id]
            definition = definitions[instance.find(W + 'abstractNumId').get(W + 'val')]
            lvl = definition.find(f'{W}lvl[@{W}ilvl="{ilvl}"]')
            override = instance.find(f'{W}lvlOverride[@{W}ilvl="{ilvl}"]/{W}startOverride')
            start = override if override is not None else lvl.find(W + 'start')
            key = (num_id, ilvl)
            value = counters.get(key, int(start.get(W + 'val')) - 1) + 1
            counters[key] = value
            fmt = lvl.find(W + 'numFmt').get(W + 'val')
            if fmt == 'decimal':
                label = str(value)
            elif fmt == 'upperLetter' and 1 <= value <= 26:
                label = chr(ord('A') + value - 1)
            elif fmt == 'decimalEnclosedCircle' and 1 <= value <= 20:
                label = chr(0x2460 + value - 1)
            else:
                raise ValueError(f'Unsupported Word numbering {fmt} for {value}')
            marker = lvl.find(W + 'lvlText').get(W + 'val').replace(f'%{int(ilvl) + 1}', label)
        paragraphs.append((text, marker))
    return paragraphs


@lru_cache(maxsize=None)
def source_paragraphs(identifier):
    with ZipFile(BASE / identifier / 'original.docx') as source:
        return original_paragraphs(source)


def restore_marker(span, marker):
    old = span[len('<span class="number">'):-len('</span>')]
    if unescape(TAG.sub('', old)) == marker:
        return span
    label = escape(marker)
    if '<' in old:
        # Some answer sheets highlight only the choice number.
        highlight = re.fullmatch(r'(<mark class="general-answer">)[^<]*(</mark>)([.]?)', old)
        if highlight is None:
            raise ValueError(f'Unexpected formatting inside number: {old!r}')
        opening, closing, suffix = highlight.groups()
        if suffix and label.endswith(suffix):
            label = opening + label[:-len(suffix)] + closing + suffix
        else:
            label = opening + label + closing
    return '<span class="number">' + label + '</span>'


def restore_region(page, opening, closing, identifier):
    start = page.index('>', page.index(opening)) + 1
    end = page.index(closing, start)
    region = page[start:end]
    original = source_paragraphs(identifier)
    paragraphs = list(PARAGRAPH.finditer(region))
    if len(paragraphs) != len(original):
        raise ValueError(f'Paragraph count differs from {identifier}')
    replacements = []
    for match, (text, marker) in zip(paragraphs, original):
        p = match.group()
        plain = unescape(TAG.sub('', NUMBER.sub('', p)))
        if plain != text or len(NUMBER.findall(p)) != int(marker is not None):
            raise ValueError(f'Paragraph differs from {identifier}: {text[:75]!r}')
        if marker is not None:
            restored = NUMBER.sub(lambda m: restore_marker(m.group(), marker), p, count=1)
            replacements.append((match.start(), match.end(), restored))
    for first, last, p in reversed(replacements):
        region = region[:first] + p + region[last:]
    return page[:start] + region + page[end:]


def restore_all(check):
    jobs = {BASE / AUTOMATION_EXAM_ID / name: [('<main', '</main>', AUTOMATION_EXAM_ID)]
            for name in ('index.html', 'print-preview.html')}
    for pair in test_pairs():
        question = pair['questionId'].removeprefix('drive-')
        answer = pair['primaryAnswerId'].removeprefix('drive-')
        folder = BASE / question
        jobs[folder / 'index.html'] = [
            ('<section id="blank-document-questions"', '</section>', question),
            ('<section id="blank-document-answers"', '</section>', answer),
        ]
        jobs[folder / 'print-preview.html'] = [('<main', '</main>', question)]
        jobs[folder / 'print-preview-answers.html'] = [('<main', '</main>', answer)]
        for answer_id in pair['answerIds']:
            identifier = answer_id.removeprefix('drive-')
            jobs[BASE / identifier / 'print-preview.html'] = [('<main', '</main>', identifier)]
    changed = {}
    for path, regions in jobs.items():
        original = page = path.read_bytes().decode('utf-8')
        for args in regions:
            page = restore_region(page, *args)
        if page != original:
            changed[path] = page
    if check and changed:
        raise SystemExit(f'{len(changed)} pages differ from their original Word numbering')
    for path, page in changed.items():
        path.write_bytes(page.encode('utf-8'))
    print(f'Checked {len(jobs)} reader and print files against Word originals. Updated {len(changed)}.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Verify without modifying files')
    restore_all(parser.parse_args().check)
