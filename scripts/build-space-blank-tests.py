"""Render the three approved space worksheets, including the teacher's eight edits."""
from pathlib import Path
from html import escape
import json

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / 'scripts/data/space-blank-tests.json').read_text())
DEST = ROOT / 'public/materials/blank-test/why-explore-space'
DEST.mkdir(parents=True, exist_ok=True)
CSS = '''
*{box-sizing:border-box}body{margin:0;background:#edf0e8;color:#222;font-family:Arial,sans-serif}
.toolbar{position:sticky;top:0;z-index:5;display:flex;align-items:center;gap:18px;flex-wrap:wrap;background:#fafbf7;border-bottom:1px solid #dce3d3;padding:16px 24px}
.toolbar a{color:#244e42;text-decoration:none;font-size:13px}.toolbar strong{color:#244e42;margin-right:auto}
button,.print-link{border:0;border-radius:5px;padding:10px 16px;background:#244e42;color:#fff;cursor:pointer;text-decoration:none;font:14px Arial,sans-serif;display:inline-flex;align-items:center}
a:focus-visible,button:focus-visible{outline:2px solid #244e42;outline-offset:3px}
.blank-tabs-toolbar{max-width:210mm}.paper{width:100%;max-width:210mm;min-height:297mm;background:#fff;margin:18px auto 28px;padding:12mm;color:#222}
.sheet-heading{border-bottom:1.5px solid #333;padding-bottom:13px;margin-bottom:16px}.eyebrow{font-size:10px;color:#536d5c;letter-spacing:.5px}
h1{font:700 27px/1.15 Georgia,'Times New Roman',serif;color:#244e42;margin:13px 0 8px}.sheet-subtitle{display:flex;justify-content:space-between;gap:12px;font-size:12px;color:#244e42;font-weight:700}
.student-fields{display:flex;justify-content:space-between;gap:10px;font:11px Arial,sans-serif;margin:0 0 12px}
.directions{font:10px/1.5 Arial,sans-serif;color:#59695d;margin:12px 0 16px}
.passage-group{border:1px solid #bdc6be;padding:16px 18px;margin:0}.paragraph{margin:0 0 19px}.paragraph:last-child{margin:0}
.paragraph h2{font:600 9px/1.3 Arial,sans-serif;color:#777;letter-spacing:.4px;margin:0 0 4px}
.passage{font:11pt/1.65 Georgia,'Times New Roman',serif;margin:0;overflow-wrap:break-word}
.blank-set-1 .passage-group{border:0;padding:0}
.blank-set-1 .passage{font-size:11.5pt;line-height:1.8}
.cloze-number{font:600 9px Arial,sans-serif;vertical-align:baseline;margin-right:4px}
.cloze-slot{white-space:nowrap}.cloze-line{display:inline-block;vertical-align:baseline;border-bottom:1px solid #333;height:1em;min-width:8ch;max-width:24ch}
.cloze-answer{background:#ffeb73;font-weight:700;text-decoration:underline;text-underline-offset:3px;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.meaning-hint{font:9pt Arial,sans-serif;color:#854331;white-space:nowrap}
.sheet-footer{border-top:1px solid #d1d8d2;color:#68776b;font:9px/1.4 Arial,sans-serif;padding-top:10px;margin-top:20px;display:flex;justify-content:space-between;gap:12px}
.print-notice{color:#854331;font-size:13px;max-width:210mm;margin:14px auto;padding:0 16px}[hidden]{display:none!important}
@media(max-width:600px){.toolbar{padding:12px 16px;gap:12px}.toolbar strong{width:100%}.paper{padding:24px 16px;min-height:0;margin-top:12px}.passage-group{padding:12px 10px}.passage,.blank-set-1 .passage{font-size:15px}.student-fields,.sheet-subtitle{flex-wrap:wrap}.blank-tabs-toolbar{gap:8px}}
@page { size:A4 portrait; margin:12mm; }
@media print {
  body { background:white; }
  .toolbar, .blank-tabs-toolbar, .print-notice, #school-print-notice, .directions,
  .sheet-footer, .screen-page-count, .paper + .paper .sheet-heading { display:none !important; }
  main, .paper { display:block; width:auto; max-width:none; min-height:0; margin:0; padding:0; }
  .sheet-heading { margin:0 0 4pt; padding:0 0 4pt; }
  .sheet-heading h1 { font:700 15pt/1.15 Arial,sans-serif; margin:3pt 0; }
  .sheet-subtitle { font-size:9pt; }
  .student-fields { font-size:8pt; margin:0 0 6pt; }
  .passage-group { border:0; padding:0; }
  .paragraph { margin:0 0 5pt; break-inside:avoid; }
  .paragraph h2 { margin:0 0 1pt; break-after:avoid; }
  .passage, .blank-set-1 .passage { font:10.5pt/1.26 Arial,sans-serif; }
  .cloze-number, .meaning-hint { font-size:8pt; }
  .cloze-line { max-width:15ch; }
}
'''
(DEST / 'worksheet.css').write_text(CSS)

def paragraph_html(text, questions, answers):
    parts = []
    cursor = 0
    for q in questions:
        start, end, number = q['start'], q['end'], q['number']
        assert text[start:end] == q['answer']
        parts.append(escape(text[cursor:start]))
        number_html = f'<sup class="cloze-number">({number})</sup>'
        if answers:
            response = f'<mark class="cloze-answer"><strong><u>{escape(q["answer"])}</u></strong></mark>'
        else:
            width = min(24, max(10, len(q['answer']) + 2))
            response = f'<span class="cloze-line" style="width:{width}ch" role="img" aria-label="{number}번 빈칸">&nbsp;</span>'
        parts.append(f'<span class="cloze-slot" data-question="{number}">{number_html}{response}</span>')
        if q.get('hint'):
            parts.append(f' <span class="meaning-hint">({escape(q["hint"])})</span>')
        cursor = end
    parts.append(escape(text[cursor:]))
    return ''.join(parts)

def sheets(s, answers):
    output = []
    label = 'Answer Key' if answers else 'Question Sheet'
    for page, (start, end) in enumerate(((1, 3), (4, 7)), 1):
        paragraphs = []
        for pnum in range(start, end + 1):
            questions = [q for q in s['questions'] if q['paragraph'] == pnum]
            body = paragraph_html(DATA['paragraphs'][pnum-1], questions, answers)
            paragraphs.append(f'<section class="paragraph" data-paragraph="{pnum}"><h2>PARAGRAPH {pnum}</h2><p class="passage">{body}</p></section>')
        fields = '<div class="student-fields"><span>Name: ____________________</span><span>Date: ______________</span><span>Score: ____ / 20</span></div>' if page == 1 else ''
        instructions = '밑줄과 노란색으로 표시된 단어 및 표현이 정답입니다.' if answers else '본문의 빈칸을 알맞은 단어 또는 표현으로 완성하세요.'
        if s['set'] == 2 and page == 1:
            instructions += ' 3번의 (= about)은 의미 힌트입니다.'
        directions = f'<p class="directions" lang="ko">{instructions}</p>' if page == 1 else ''
        output.append(f'''<article class="paper blank-set-{s['set']}" lang="en" aria-label="{label} {page}쪽"><header class="sheet-heading"><div class="eyebrow">HIGH SCHOOL 2 / UNIT 6 / LESSON 1</div><h1>Why Explore Space?</h1><div class="sheet-subtitle"><span>Blank Test {s['set']} / 20 questions</span><span>{label}<span class="screen-page-count"> / {page} of 2</span></span></div></header>{fields}{directions}<div class="passage-group" aria-label="Paragraphs {start}-{end}">{''.join(paragraphs)}</div><footer class="sheet-footer"><span>School Textbook Material / Blank Test {s['set']}</span><span>Paragraphs {start}-{end} / {page} of 2</span></footer></article>''')
    return ''.join(output)

def document(title, body, scripts=''):
    return f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{escape(title)} | School Textbook Material</title><link rel="stylesheet" href="/materials/blank-test/tabs.css"><link rel="stylesheet" href="worksheet.css?v=2"></head><body>{body}{scripts}</body></html>'

for s in DATA['sets']:
    n = s['set']
    assert len(s['questions']) == 20
    assert [q['number'] for q in s['questions']] == list(range(1, 21))
    toolbar = f'<header class="toolbar"><a href="/?grade=2&amp;unit=6&amp;lesson=1#unit-6">← 고2 · Unit 6 · Lesson 1</a><strong>Why Explore Space? · Blank Test {n}</strong></header>'
    tabs = f'''<div class="blank-tabs-toolbar"><div role="tablist" aria-label="문제와 정답 선택"><button id="blank-tab-questions" type="button" role="tab" aria-selected="true" aria-controls="blank-document-questions">문제</button> <button id="blank-tab-answers" type="button" role="tab" aria-selected="false" aria-controls="blank-document-answers" tabindex="-1">정답</button></div><div class="blank-tabs-print" data-blank-controls="questions"><button type="button" data-browser-print class="print-link">문제 인쇄</button></div><div class="blank-tabs-print" data-blank-controls="answers" hidden><button type="button" data-browser-print class="print-link">정답 인쇄</button></div></div>'''
    panels = ''.join(f'<section class="blank-document-panel" id="blank-document-{side}" role="tabpanel" aria-labelledby="blank-tab-{side}"{(" hidden" if side == "answers" else "")}>{sheets(s, side == "answers")}</section>' for side in ['questions', 'answers'])
    body = toolbar + '<div class="blank-tabs-shell">' + tabs + '<main>' + panels + '</main></div>'
    (DEST / f'set-{n}.html').write_text(document(f'Blank Test {n} · Why Explore Space?', body, '<script src="/materials/blank-test/tabs.js" defer></script><script src="/materials/print.js?v=14" defer></script>'))
    for side in ['questions', 'answers']:
        back = f'set-{n}.html' + ('#answers' if side == 'answers' else '')
        bar = f'<header class="toolbar"><a href="{back}">돌아가기</a><strong>Blank Test {n} · 인쇄 미리보기</strong><button type="button" data-browser-print>인쇄</button></header><p class="print-notice" data-print-unavailable hidden role="status">인쇄창이 열리지 않았습니다. 브라우저에서 Ctrl+P로 인쇄할 수 있습니다.</p>'
        (DEST / f'set-{n}-print-{side}.html').write_text(document(f'인쇄 미리보기 · Blank Test {n}', bar + '<main>' + sheets(s, side == 'answers') + '</main>', '<script src="/materials/print.js?v=14" defer></script>'))

catalog_path = ROOT / 'app/imported-documents.json'
catalog = json.loads(catalog_path.read_text())
for n in (1, 2, 3):
    material_id = f'grade-2-unit-6-lesson-1-blank-test-{n}'
    entry = {'id': material_id, 'title': f'Blank Test {n}', 'grade': 2, 'unit': '6', 'lesson': '1',
             'filename': f'Why Explore Space? - Blank Test {n}', 'size': 0,
             'created_at': '2026-11-15T17:20:00+09:00',
             'document': {'href': f'/materials/blank-test/why-explore-space/set-{n}.html',
                          'description': '20문항 · 문제용 + 답지용 · 인쇄'}}
    index = next((i for i, item in enumerate(catalog) if item['id'] == material_id), None)
    if index is None:
        catalog.append(entry)
    else:
        catalog[index] = entry
catalog_path.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + '\n')
print('Built three approved 20-question blank tests, answer panels, and single-page print layouts.')
