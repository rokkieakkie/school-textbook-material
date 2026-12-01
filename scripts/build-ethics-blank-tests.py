"""Build the three approved Invest in Ethics worksheets and their print views."""
import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "public/materials/blank-test/invest-in-ethics"
PASSAGE = json.loads((ROOT / "scripts/data/invest-in-ethics-paragraphs.json").read_text())
PARAGRAPH_NUMBERS = [1, 2, 3, 3, 4, 5]
# Brackets locate the exact occurrence when the same answer appears more than once.
SETS = [
    [
        ["Greed", "justify", "welfare"],
        ["responsibility", "oversimplification", "sustainable", "criteria"],
        ["initiatives", "transparency", "accountable", "measurable"],
        ["potential investments", "resilient", "cash flows"],
        ["objective", "indicators", "carbon emissions", "vary"],
        ["bottom lines", "sustainability"],
    ], [
        ["passionate", "countless [investors]", "corporate practices"],
        ["mentality", "desires as [profits]", "societal impact", "financial returns"],
        ["reputation", "sincerely"],
        ["ratings", "financial institutions", "forward-thinking", "majority", "organization"],
        ["transparent", "third-party", "waste disposal", "weighed"],
        ["by any means necessary", "profit [strategy]"],
    ], [
        ["delivering", "went [on] to use", "well-being"],
        ["trace its roots", "meet the desires", "interpretation", "corporate governance"],
        ["expectations", "convinced", "opened the doors to"],
        ["judge", "innovative", "academic studies", "translated to"],
        ["gold standard", "rely on", "executive compensation", "industries"],
        ["best interests at heart", "profit strategy"],
    ],
]
STYLES = """
<link rel="stylesheet" href="/materials/blank-test/tabs.css">
<link rel="stylesheet" href="/materials/blank-test/why-explore-space/worksheet.css?v=2">
<link rel="stylesheet" href="worksheet.css?v=3">
"""
PRINT_SCRIPT = '<script defer src="/materials/true-false/why-explore-space/worksheet-print.js?v=2"></script>'
TABS_SCRIPT = '<script defer src="/materials/blank-test/tabs.js"></script>'
BACK = '/?grade=1&amp;unit=6&amp;lesson=2#unit-6'


def document(n, body, scripts):
    return f'''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Invest in Ethics · Blank Test {n}</title>{STYLES}</head><body>{body}{scripts}</body></html>
'''


def question_slot(answer, number, is_key, is_choice):
    marked = f'<mark class="cloze-answer">{escape(answer)}</mark>'
    if is_choice:
        value = f'(in / {marked if is_key else "on"} / at / of)'
    elif is_key:
        value = marked
    else:
        value = ' '.join(
            f'<span class="cloze-line" style="width:{max(4, len(word) + 2)}ch"></span>'
            for word in answer.split()
        )
    return f'<span class="cloze-slot" data-question="{number}"><sup class="cloze-number">({number})</sup>{value}</span>'


def worksheet(n, is_key):
    paragraphs = {}
    number = 0
    for text, paragraph, targets in zip(PASSAGE, PARAGRAPH_NUMBERS, SETS[n - 1], strict=True):
        cursor = 0
        parts = []
        for target in targets:
            with_context = re.fullmatch(r'(.*?)\[(.+?)\](.*)', target)
            prefix, answer, suffix = with_context.groups() if with_context else ('', target, '')
            start = text.index(prefix + answer + suffix, cursor) + len(prefix)
            number += 1
            parts.extend([escape(text[cursor:start]), question_slot(answer, number, is_key, n == 3 and number == 2)])
            cursor = start + len(answer)
        parts.append(escape(text[cursor:]))
        paragraphs.setdefault(paragraph, []).append(''.join(parts))
    assert number == 20
    label = 'Answer Key' if is_key else 'Question Sheet'
    fields = ('<div class="student-fields"><span>Name: ____________________</span>'
              '<span>Date: ______________</span><span>Score: ____ / 20</span></div>') if not is_key else ''
    sections = ''.join(
        f'<section class="paragraph"><h2>PARAGRAPH {paragraph}</h2><p class="passage">{" ".join(parts)}</p></section>'
        for paragraph, parts in paragraphs.items()
    )
    return f'''<article class="paper blank-set-{n}" lang="en"><header class="sheet-heading">
<div class="eyebrow">HIGH SCHOOL 1 / UNIT 6 / LESSON 2</div><h1>Invest in Ethics</h1>
<div class="sheet-subtitle"><span>Blank Test {n} / 20 questions</span><span>{label}</span></div></header>
{fields}<div class="passage-group">{sections}</div></article>'''


def build(n):
    panels, tabs, controls = [], [], []
    for side, name in (('questions', '문제'), ('answers', '정답')):
        is_key = side == 'answers'
        hidden = ' hidden' if is_key else ''
        body = worksheet(n, is_key)
        preview = f'set-{n}-print-{side}.html'
        back = f'set-{n}.html' + ('#answers' if is_key else '')
        tabs.append(f'<button type="button" id="blank-tab-{side}" role="tab" aria-controls="blank-document-{side}" aria-selected="{str(not is_key).lower()}" tabindex="{-1 if is_key else 0}">{name}</button>')
        controls.append(f'<div class="blank-tabs-print" data-blank-controls="{side}"{hidden}><a class="print-link" href="{preview}?print=1">{name} 인쇄</a></div>')
        panels.append(f'<section id="blank-document-{side}" role="tabpanel" class="blank-document-panel" aria-labelledby="blank-tab-{side}"{hidden}>{body}</section>')
        toolbar = f'<header class="toolbar"><a href="{back}">돌아가기</a><strong>Invest in Ethics · Blank Test {n} · {name}</strong><button type="button" data-print-sheet>인쇄</button></header>'
        notice = '<p class="print-notice" data-print-unavailable hidden role="status">인쇄 창이 열리지 않으면 브라우저 메뉴에서 인쇄를 선택하세요.</p>'
        (OUTPUT / preview).write_text(document(n, toolbar + notice + '<main>' + body + '</main>', PRINT_SCRIPT))
    toolbar = f'<header class="toolbar"><a href="{BACK}">← 고1 · Unit 6 · Lesson 2</a><strong>Invest in Ethics · Blank Test {n}</strong></header>'
    tools = f'<div class="blank-tabs-toolbar"><div role="tablist" aria-label="문제와 정답 선택">{" ".join(tabs)}</div>{"".join(controls)}</div>'
    (OUTPUT / f'set-{n}.html').write_text(document(n, toolbar + f'<div class="blank-tabs-shell">{tools}<main>{"".join(panels)}</main></div>', TABS_SCRIPT))


if __name__ == '__main__':
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for n in range(1, 4):
        build(n)
