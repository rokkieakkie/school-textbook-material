"""Publish the teacher-approved 20 targets from the Hold Out on Handouts demo."""
from pathlib import Path
from html import escape
import json
import re

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / 'scripts/data/handouts-blank-test-2.json').read_text())
DEST = ROOT / 'public/materials/blank-test/hold-out-on-handouts'
DEST.mkdir(parents=True, exist_ok=True)
TITLE = 'Hold Out on Handouts'
targets = [word for paragraph in DATA['paragraphs'] for word in re.findall(r'\[\[(.*?)\]\]', paragraph)]
assert targets == DATA['targets'] and len(targets) == len(set(targets)) == 20
assert len(DATA['paragraphs']) == 6

def sheets(answers):
    output, number = [], 0
    label = 'Answer Key' if answers else 'Question Sheet'
    for page, (start, end) in enumerate(((1, 3), (4, 6)), 1):
        paragraphs = []
        for pnum in range(start, end + 1):
            parts = []
            for part in re.split(r'(\[\[.*?\]\])', DATA['paragraphs'][pnum - 1]):
                if part.startswith('[['):
                    number += 1
                    answer = part[2:-2]
                    if answers:
                        value = f'<mark class="cloze-answer"><strong><u>{escape(answer)}</u></strong></mark>'
                    else:
                        value = f'<span class="cloze-line" style="width:{max(10, len(answer) + 2)}ch" role="img" aria-label="{number}번 빈칸">&nbsp;</span>'
                    parts.append(f'<span class="cloze-slot" data-question="{number}"><sup class="cloze-number">({number})</sup>{value}</span>')
                else:
                    parts.append(escape(part))
            paragraphs.append(f'<section class="paragraph" data-paragraph="{pnum}"><h2>PARAGRAPH {pnum}</h2><p class="passage">{"".join(parts)}</p></section>')
        fields = '<div class="student-fields"><span>Name: ____________________</span><span>Date: ______________</span><span>Score: ____ / 20</span></div>' if page == 1 else ''
        instructions = '밑줄과 노란색으로 표시된 단어가 정답입니다.' if answers else ''
        directions = f'<p class="directions" lang="ko">{instructions}</p>' if page == 1 and instructions else ''
        output.append(f'''<article class="paper" lang="en" aria-label="{label} {page}쪽"><header class="sheet-heading"><div class="eyebrow">HIGH SCHOOL 1 / UNIT 3 / LESSON 2</div><h1>{TITLE}</h1><div class="sheet-subtitle"><span>Blank Test 2 / 20 questions</span><span>{label}<span class="screen-page-count"> / {page} of 2</span></span></div></header>{fields}{directions}<div class="passage-group" aria-label="Paragraphs {start}-{end}">{''.join(paragraphs)}</div><footer class="sheet-footer"><span>School Textbook Material / Blank Test 2</span><span>Paragraphs {start}-{end} / {page} of 2</span></footer></article>''')
    assert number == 20
    return ''.join(output)

def document(title, body, scripts=''):
    return f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{escape(title)} | School Textbook Material</title><link rel="stylesheet" href="/materials/blank-test/tabs.css"><link rel="stylesheet" href="worksheet.css?v=1"><link rel="stylesheet" href="/materials/blank-test/hold-out-on-handouts/readability.css?v=2"></head><body>{body}{scripts}</body></html>'

toolbar = f'<header class="toolbar"><a href="/?grade=1&amp;unit=3&amp;lesson=2#unit-3">← 고1 · Unit 3 · Lesson 2</a><strong>{TITLE} · Blank Test 2</strong></header>'
tabs = '''<div class="blank-tabs-toolbar"><div role="tablist" aria-label="문제와 정답 선택"><button id="blank-tab-questions" type="button" role="tab" aria-selected="true" aria-controls="blank-document-questions">문제</button> <button id="blank-tab-answers" type="button" role="tab" aria-selected="false" aria-controls="blank-document-answers" tabindex="-1">정답</button></div><div class="blank-tabs-print" data-blank-controls="questions"><button type="button" data-browser-print class="print-link">문제 인쇄</button></div><div class="blank-tabs-print" data-blank-controls="answers" hidden><button type="button" data-browser-print class="print-link">정답 인쇄</button></div></div>'''
panels = ''.join(f'<section class="blank-document-panel" id="blank-document-{side}" role="tabpanel" aria-labelledby="blank-tab-{side}"{(" hidden" if side == "answers" else "")}>{sheets(side == "answers")}</section>' for side in ['questions', 'answers'])
body = toolbar + '<div class="blank-tabs-shell">' + tabs + '<main>' + panels + '</main></div>'
(DEST / 'set-2.html').write_text(document(f'Blank Test 2 · {TITLE}', body, '<script src="/materials/blank-test/tabs.js" defer></script><script src="/materials/print.js?v=14" defer></script>'))
for side in ['questions', 'answers']:
    back = 'set-2.html' + ('#answers' if side == 'answers' else '')
    bar = f'<header class="toolbar"><a href="{back}">돌아가기</a><strong>{TITLE} · Blank Test 2</strong><button type="button" data-browser-print>인쇄</button></header><p class="print-notice" data-print-unavailable hidden role="status">인쇄창이 열리지 않았습니다. 브라우저에서 Ctrl+P로 인쇄할 수 있습니다.</p>'
    (DEST / f'set-2-print-{side}.html').write_text(document(f'{TITLE} · Blank Test 2', bar + '<main>' + sheets(side == 'answers') + '</main>', '<script src="/materials/print.js?v=14" defer></script>'))

catalog_path = ROOT / 'app/imported-documents.json'
catalog = json.loads(catalog_path.read_text())
material_id = 'grade-1-unit-3-lesson-2-blank-test-2'
entry = {'id': material_id, 'title': 'Blank Test 2', 'grade': 1, 'unit': '3', 'lesson': '2',
         'filename': 'Hold Out on Handouts - Blank Test 2', 'size': 0,
         'created_at': '2026-11-16T17:00:00+09:00',
         'document': {'href': '/materials/blank-test/hold-out-on-handouts/set-2.html',
                      'description': '20문항 · 문제용 + 답지용 · 인쇄'}}
index = next((i for i, item in enumerate(catalog) if item['id'] == material_id), None)
if index is None:
    catalog.append(entry)
else:
    catalog[index] = entry
catalog_path.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + '\n')
print('Added Hold Out on Handouts Blank Test 2: 20 approved questions, answers, and print pages.')
