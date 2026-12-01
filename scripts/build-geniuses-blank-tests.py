"""Build the two mixed cloze worksheets from the Unit 9 Lesson 2 transcription."""
import json
import re
from dataclasses import dataclass
from html import escape
from pathlib import Path
from xml.etree import ElementTree

from geniuses_print_pdf import write_print_pdf

ROOT = Path(__file__).resolve().parents[1]
BASE = '/materials/blank-test/are-geniuses-normal'
OUTPUT = ROOT / 'public' / BASE.lstrip('/')
TITLE = 'Are Geniuses Normal?'
SOURCE = ROOT / 'public/materials/drive/material-03fdf670574b07/index.html'


@dataclass(frozen=True)
class Target:
    answer: str
    choices: tuple = ()
    hint: str = ''
    after: str = ''


SETS = {
    2: [
        [Target('eccentric'), Target('seldom', hint='hardly')],
        [Target('with', ('to', 'with', 'for'), after='associate creativity '), Target('fictional'), Target('identical')],
        [Target('innovators'), Target('imagination'), Target('of', ('for', 'of', 'to'), after='worthy ')],
        [Target('literary', ('literal', 'literary')), Target('immortal', hint='everlasting'), Target('rigid')],
        [Target('anecdote'), Target('in', ('on', 'at', 'in'), after='what they have '), Target('label')],
        [Target('what that means', ('what that means', 'what does that mean')), Target('invitations')],
        [Target('exceptional'), Target('achievements'), Target('to grant', ('granting', 'to grant'))],
        [Target('trait', after='rare personality ')],
    ],
    3: [
        [Target('is said', ('is said', 'is saying')), Target('at a time', ('at the time', 'at a time'))],
        [Target('being different'), Target('was shown', ('was shown', 'was showing')), Target('accurate')],
        [Target('particularly', ('particular', 'particularly')), Target('supplies'), Target('is shared', ('shares', 'is shared'))],
        [Target('who', ('who', 'whom'), after='creators '), Target('poems and plays')],
        [Target('personality'), Target('psychologist'), Target('considered', ('considering', 'considered')), Target('explaining', ('explaining', 'explained'))],
        [Target('secrets', ('secret', 'secrets')), Target('yours', ('your', 'yours'))],
        [Target('influential'), Target('above all'), Target('sent', ('sent', 'sending'))],
        [Target('concept')],
    ],
}


def read_passage():
    paragraphs = []
    for fragment in re.findall(r'<p\b[^>]*>.*?</p>', SOURCE.read_text(), re.S):
        p = ElementTree.fromstring(fragment)
        if p.get('class') == 'paragraph' and ''.join(p.itertext()).strip().startswith('Paragraph '):
            paragraphs.append([])
        if p.get('class') == 'item':
            p.remove(p.find('span[@class="number"]'))
            paragraphs[-1].append(''.join(p.itertext()).strip())
    return [' '.join(p).replace('. in one study', '. In one study').replace('- or so', '—or so')
            .replace('art- within', 'art—within').replace('creative- I', 'creative—I')
            .replace('( in which', '(in which').replace('quiet thoroughly', 'quiet, thoroughly') for p in paragraphs]


def slot(target, number, test, key):
    answer = escape(target.answer)
    marked = f'<mark class="cloze-answer">{answer}</mark>'
    if target.choices:
        assert target.answer in target.choices
        options = [marked if key and opt == target.answer else escape(opt) for opt in target.choices]
        content = '(' + ' / '.join(options) + ')'
    else:
        lines = [f'<span class="cloze-line" style="width:{max(5, len(word) + 3)}ch"></span>'
                 for word in target.answer.split()]
        if target.hint:
            content = f'({marked if key else lines[0]} / = {escape(target.hint)})'
        elif key:
            content = marked
        elif (test, number) == (3, 3):
            content = ' '.join(f'({line})' for line in lines)
        elif (test, number) == (3, 10):
            content = '(' + ' '.join(lines) + ')'
        else:
            content = ' '.join(lines)
    style = 'choice' if target.choices else 'blank'
    return f'<span class="cloze-slot {style}" data-question="{number}"><sup class="cloze-number">({number})</sup>{content}</span>'


def sheets(test, key, paragraphs):
    sections, number = [], 0
    for pnum, (passage, targets) in enumerate(zip(paragraphs, SETS[test], strict=True), 1):
        parts, cursor = [], 0
        for target in targets:
            start = passage.index(target.after + target.answer, cursor) + len(target.after)
            number += 1
            parts.extend([escape(passage[cursor:start]), slot(target, number, test, key)])
            cursor = start + len(target.answer)
        parts.append(escape(passage[cursor:]))
        sections.append(f'<section class="paragraph"><h2>PARAGRAPH {pnum}</h2><p class="passage">{"".join(parts)}</p></section>')
    assert number == 20 and len(sections) == 8
    label = 'Answer Key' if key else 'Question Sheet'
    fields = '' if key else '<div class="student-fields"><span>Name: ____________________</span><span>Date: ______________</span><span>Score: ____ / 20</span></div>'
    pages = []
    side = 'answers' if key else 'questions'
    for page, group in enumerate((sections[:4], sections[4:]), 1):
        artwork = ''
        if test == 2:
            artwork = (f'<img class="print-page-image" src="set-2-{side}-{page}.svg" '
                       f'alt="{label}, page {page} of 2, paragraphs {4 * page - 3}–{4 * page}">')
        pages.append(f'''<article class="paper" lang="en">{artwork}<header class="sheet-heading">
<div class="eyebrow">HIGH SCHOOL 2 / UNIT 9 / LESSON 2</div><h1>{TITLE}</h1>
<div class="sheet-subtitle"><span>Blank Test {test} / 20 questions</span><span>{label} · {page} / 2</span></div></header>
{fields if page == 1 else ''}<div class="passage-group">{"".join(group)}</div></article>''')
    return '\n'.join(pages)


def document(test, body, script):
    print_style = '<link rel="stylesheet" href="set-2-print.css">' if test == 2 else ''
    return f'''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{TITLE} · Blank Test {test}</title><link rel="stylesheet" href="/materials/blank-test/tabs.css">
<link rel="stylesheet" href="/materials/blank-test/why-explore-space/worksheet.css?v=2"><link rel="stylesheet" href="worksheet.css">{print_style}</head>
<body>{body}{script}</body></html>
'''


def build(test, paragraphs):
    tabs, controls, panels = [], [], []
    for side, name in [('questions', '문제'), ('answers', '정답')]:
        key = side == 'answers'
        hidden = ' hidden' if key else ''
        sheet = sheets(test, key, paragraphs)
        back = f'set-{test}.html' + ('#answers' if key else '')
        preview = f'set-{test}-print-{side}.html'
        tabs.append(f'<button type="button" id="blank-tab-{side}" role="tab" aria-controls="blank-document-{side}" aria-selected="{str(not key).lower()}" tabindex="{-1 if key else 0}">{name}</button>')
        controls.append(f'<div class="blank-tabs-print" data-blank-controls="{side}"{hidden}></div>')
        panels.append(f'<section class="blank-document-panel" id="blank-document-{side}" role="tabpanel" aria-labelledby="blank-tab-{side}"{hidden}>{sheet}</section>')
        bar = f'<header class="toolbar"><a href="{back}">돌아가기</a><strong>{TITLE} · Blank Test {test} · {name}</strong><button type="button" data-school-print data-print-file="set-{test}-{side}.pdf">인쇄</button></header>'
        (OUTPUT / preview).write_text(document(test, bar + '<main>' + sheet + '</main>', '<script type="module" src="/materials/native-print.mjs"></script>'))
        write_print_pdf(OUTPUT / preview, OUTPUT / f'set-{test}-{side}.pdf')
    bar = f'<header class="toolbar"><a href="/?grade=2&amp;unit=9&amp;lesson=2#unit-9">← 고2 · Unit 9 · Lesson 2</a><strong>{TITLE} · Blank Test {test}</strong></header>'
    print_button = (f'<button class="sheet-print" type="button" data-school-print '
                    f'data-print-questions="set-{test}-questions.pdf" data-print-answers="set-{test}-answers.pdf">인쇄</button>')
    toolbar = f'<div class="blank-tabs-toolbar"><div role="tablist" aria-label="문제와 정답 선택">{" ".join(tabs)}</div>{"".join(controls)}{print_button}</div>'
    reader = bar + f'<div class="blank-tabs-shell">{toolbar}<main>{"".join(panels)}</main></div>'
    (OUTPUT / f'set-{test}.html').write_text(document(test, reader, '<script defer src="/materials/blank-test/tabs.js"></script>'))


if __name__ == '__main__':
    OUTPUT.mkdir(parents=True, exist_ok=True)
    paragraphs = read_passage()
    catalog = ROOT / 'app/imported-documents.json'
    entries = json.loads(catalog.read_text())
    for test in SETS:
        build(test, paragraphs)
        material_id = f'grade-2-unit-9-lesson-2-blank-test-{test}'
        entry = dict(id=material_id, title=f'Blank Test {test}', grade=2, unit='9', lesson='2',
                     filename=f'{TITLE} - Blank Test {test}', size=0, created_at='2026-11-26T18:00:00+09:00',
                     document=dict(href=f'{BASE}/set-{test}.html', description='20문항 · 문제용 + 답지용 · 인쇄'))
        entries = [e for e in entries if e['id'] != material_id]
        entries.append(entry)
    catalog.write_text(json.dumps(entries, ensure_ascii=False, indent=2) + '\n')
