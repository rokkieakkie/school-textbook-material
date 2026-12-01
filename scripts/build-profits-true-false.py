"""Render Profits or the Planet True or False sets from their question data."""
from pathlib import Path
import html
import json

ROOT = Path(__file__).resolve().parent.parent
SETS = json.loads((ROOT / 'scripts/data/profits-true-false.json').read_text())
DEST = ROOT / 'public/materials/true-false/profits-or-the-planet'
DEST.mkdir(parents=True, exist_ok=True)
esc = html.escape

CSS = '''
*{box-sizing:border-box}body{margin:0;background:#edf0e8;color:#222;font-family:Arial,sans-serif}
.toolbar{position:sticky;top:0;z-index:5;display:flex;align-items:center;gap:18px;flex-wrap:wrap;background:#fafbf7;border-bottom:1px solid #dce3d3;padding:16px 24px}
.toolbar a{color:#244e42;text-decoration:none;font-size:13px}.toolbar strong{color:#244e42;margin-right:auto}
button,.print-link{border:0;border-radius:5px;padding:10px 16px;background:#244e42;color:#fff;cursor:pointer;text-decoration:none;font:14px Arial,sans-serif;display:inline-flex;align-items:center}
a:focus-visible,button:focus-visible{outline:2px solid #244e42;outline-offset:3px}
.blank-tabs-toolbar{max-width:210mm}.paper{width:100%;max-width:210mm;min-height:297mm;background:#fff;margin:18px auto 28px;padding:12mm;color:#222}
.sheet-heading{border-bottom:1px solid #9cac9f;padding-bottom:12px;margin-bottom:15px}.eyebrow{font-size:10px;color:#536d5c;letter-spacing:.5px}
h1{font:700 25px/1.2 Georgia,'Times New Roman',serif;color:#244e42;margin:13px 0 8px}.sheet-subtitle{display:flex;justify-content:space-between;gap:12px;font-size:12px;color:#244e42;font-weight:700}
.student-fields{display:flex;justify-content:space-between;gap:12px;font:10px Arial,sans-serif;margin:14px 0}
.directions{font:10px/1.5 Arial,sans-serif;color:#59695d;margin:12px 0 16px}
.question-group{border:0;padding:13px 15px;margin:0 0 16px;break-inside:avoid}
.question-group h2{font:700 10px Arial,sans-serif;color:#546d5d;letter-spacing:.4px;margin:0 0 14px}
.question-group ol{list-style:none;margin:0;padding:0}.question-item{margin:0 0 12px;break-inside:avoid}.question-item:last-child{margin-bottom:0}
.question-row{display:grid;grid-template-columns:22px minmax(0,1fr) 55px;gap:9px;align-items:start}
.question-number{font:700 11px/1.6 Arial,sans-serif;color:#244e42}.statement{font:11pt/1.5 Georgia,'Times New Roman',serif;margin:0;overflow-wrap:break-word}
.answer-choice{font:11px/1.6 Arial,sans-serif;text-align:center;white-space:nowrap;letter-spacing:.5px}
.answer-label{font:700 11px/1.6 Arial,sans-serif;text-align:center;background:#fff09a;padding:0 4px;border-radius:2px;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.correction{font:9px/1.45 Arial,sans-serif;color:#854331;margin:4px 0 0 31px;overflow-wrap:break-word}
.sheet-footer{border-top:1px solid #d1d8d2;color:#68776b;font:9px/1.4 Arial,sans-serif;padding-top:10px;margin-top:20px;display:flex;justify-content:space-between;gap:12px}
.print-notice{color:#854331;font-size:13px;max-width:210mm;margin:14px auto;padding:0 16px}
[hidden]{display:none!important}
@media(max-width:600px){.toolbar{padding:12px 16px;gap:12px}.toolbar strong{width:100%}.paper{padding:24px 16px;min-height:0;margin-top:12px}.question-group{padding:12px 10px}.question-row{grid-template-columns:19px minmax(0,1fr) 45px;gap:6px}.statement{font-size:14px}.student-fields{flex-wrap:wrap}.correction{margin-left:25px;font-size:10px}.sheet-subtitle{flex-wrap:wrap}.blank-tabs-toolbar{gap:8px}}
@page{size:A4;margin:12mm}
@media print{body{background:#fff}.toolbar,.blank-tabs-toolbar,.print-notice{display:none!important}.paper{max-width:none;min-height:0;padding:0;margin:0}.sheet-heading{margin-bottom:10px;padding-bottom:10px}.question-group{margin-bottom:12px;padding:12px 14px}.question-item{margin-bottom:10px}.question-group h2{margin-bottom:11px}.statement{font-size:10.5pt;line-height:1.45}.correction{font-size:8pt;line-height:1.35}.sheet-footer{margin-top:14px}.blank-document-panel[hidden]{display:none!important}}
'''
(DEST / 'worksheet.css').write_text(CSS)

def sheet(set_number, questions, answers):
    label = 'Answer Key' if answers else 'Question Sheet'
    instructions = ('Highlighted labels show the answers. Explanations refer to the original passage.' if answers else
                    'Decide whether each statement is true or false according to the passage. Circle T or F.')
    groups = []
    for group_index in range(2):
        items = []
        for number, (paragraph, statement, answer, correction) in enumerate(questions[group_index*5:group_index*5+5], group_index*5+1):
            response = f'<strong class="answer-label">{"TRUE" if answer else "FALSE"}</strong>' if answers else '<span class="answer-choice">T / F</span>'
            explanation = f'<p class="correction"><strong>{"Explanation:" if answer else "Correction:"}</strong> {esc(correction)}</p>' if answers and correction else ''
            items.append(f'<li class="question-item" data-question="{number}" data-paragraph="{paragraph}"><div class="question-row"><span class="question-number">{number}</span><p class="statement">{esc(statement)}</p>{response}</div>{explanation}</li>')
        groups.append(f'<section class="question-group" aria-label="Paragraphs {group_index*3+1}-{group_index*3+3}"><h2>PARAGRAPHS {group_index*3+1}-{group_index*3+3}</h2><ol start="{group_index*5+1}">{"".join(items)}</ol></section>')
    paper_class = 'paper' + ((' paper-answers' if answers else ' paper-questions') if set_number == 2 else '')
    return f'''<article class="{paper_class}" lang="en"><header class="sheet-heading"><div class="eyebrow">HIGH SCHOOL 1 / UNIT 6 / LESSON 1</div><h1>Profits or the Planet</h1><div class="sheet-subtitle"><span>True or False - Set {set_number}</span><span>{label} / 10 questions</span></div></header><div class="student-fields"><span>Name: ____________________</span><span>Date: ______________</span><span>Score: ____ / 10</span></div><p class="directions">{instructions}</p>{''.join(groups)}<footer class="sheet-footer"><span>School Textbook Material / Profits or the Planet</span><span>Set {set_number} / {label}</span></footer></article>'''

def document(title, body, scripts='', set_number=1):
    set_print = '<link rel="stylesheet" media="print" href="/materials/true-false/profits-or-the-planet/set-2-print.css?v=2">' if set_number == 2 else ''
    return f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{esc(title)} | School Textbook Material</title><link rel="stylesheet" href="/materials/blank-test/tabs.css"><link rel="stylesheet" href="/materials/true-false/the-value-of-lies/worksheet.css?v=1"><script src="/materials/true-false/resume-view.js?v=2" defer></script><link rel="stylesheet" media="print" href="/materials/the-value-of-lies/print.css"><link rel="stylesheet" href="/materials/true-false/hold-out-on-handouts/print-fit.css?v=1">{set_print}</head><body>{body}{scripts}</body></html>'

for set_number, questions in enumerate(SETS, 1):
    assert len(questions) == 10 and sum(q[2] for q in questions) == 5
    toolbar = f'<header class="toolbar"><a href="/?grade=1&amp;unit=6&amp;lesson=1#unit-6">← 고1 · Unit 6 · Lesson 1</a><strong>Profits or the Planet · True or False Set {set_number}</strong></header>'
    tabs = f'''<div class="blank-tabs-toolbar"><div role="tablist" aria-label="문제와 정답 선택"><button id="blank-tab-questions" type="button" role="tab" aria-selected="true" aria-controls="blank-document-questions">문제</button> <button id="blank-tab-answers" type="button" role="tab" aria-selected="false" aria-controls="blank-document-answers" tabindex="-1">정답</button></div><div class="blank-tabs-print" data-blank-controls="questions"><button type="button" class="print-link" data-browser-print>문제 인쇄</button></div><div class="blank-tabs-print" data-blank-controls="answers" hidden><button type="button" class="print-link" data-browser-print>정답 인쇄</button></div></div>'''
    panels = ''.join(f'<section class="blank-document-panel" id="blank-document-{side}" role="tabpanel" aria-labelledby="blank-tab-{side}"{(" hidden" if side=="answers" else "")}>{sheet(set_number, questions, side=="answers")}</section>' for side in ['questions','answers'])
    body = toolbar + '<div class="blank-tabs-shell">' + tabs + '<main>' + panels + '</main></div>'
    (DEST / f'set-{set_number}.html').write_text(document(f'True or False Set {set_number} · Profits or the Planet', body, '<script src="/materials/blank-test/tabs.js" defer></script><script src="/materials/print.js?v=14" defer></script>', set_number=set_number))
    for side in ['questions','answers']:
        back = f'set-{set_number}.html' + ('#answers' if side=='answers' else '')
        bar = f'<header class="toolbar"><a href="{back}">돌아가기</a><strong>Profits or the Planet · True or False Set {set_number}</strong><button type="button" data-browser-print>인쇄</button></header><p class="print-notice" data-print-unavailable hidden role="status">인쇄창이 열리지 않았습니다. 브라우저에서 Ctrl+P로 인쇄할 수 있습니다.</p>'
        (DEST / f'set-{set_number}-print-{side}.html').write_text(document(f'Profits or the Planet · True or False Set {set_number}', bar+'<main>'+sheet(set_number,questions,side=='answers')+'</main>', '<script src="/materials/print.js?v=14" defer></script>', set_number=set_number))

catalog_path = ROOT / 'app/imported-documents.json'
catalog = json.loads(catalog_path.read_text())
for set_number in range(1, len(SETS) + 1):
    material_id=f'grade-1-unit-6-lesson-1-true-false-set-{set_number}'
    entry={'id':material_id,'title':f'True or False Set {set_number}','grade':1,'unit':'6','lesson':'1',
           'filename':f'Profits or the Planet - True or False Set {set_number}', 'size':0,
           'created_at':'2026-11-18T09:00:00+09:00',
           'document':{'href':f'/materials/true-false/profits-or-the-planet/set-{set_number}.html','description':'10문항 · 문제용 + 답지용 · 인쇄'}}
    existing = next((i for i,m in enumerate(catalog) if m['id']==material_id),None)
    if existing is None:catalog.append(entry)
    else:catalog[existing]=entry
catalog_path.write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n')
print(f'Built {len(SETS)} True or False sets with question, answer, and print views.')
