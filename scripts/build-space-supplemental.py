"""Build the Grade 2 supplemental passage and its four worksheets from the exam text."""
import json
import re
from html import escape
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "scripts/data/space-supplemental.json").read_text())
DEST = ROOT / "public/materials/supplemental/space"
TITLE = DATA["title"]
SOURCE = DATA["paragraphs"]
BACK = "/?grade=2#supplemental-reading"
PUBLIC = "/materials/"
HANDOUTS = "blank-test/hold-out-on-handouts/"
ESC = escape
assert len(SOURCE) == 3


def split_passage(targets):
    rows, number = [], 0
    for text, words in zip(SOURCE, targets, strict=True):
        parts, cursor = [], 0
        for word in words:
            found = re.search(r"(?<!\w)" + re.escape(word) + r"(?!\w)", text[cursor:])
            if not found:
                raise ValueError(f"Missing or out-of-order blank: {word}")
            start, stop = cursor + found.start(), cursor + found.end()
            number += 1
            parts.extend([(0, text[cursor:start]), (number, word)])
            cursor = stop
        rows.append(parts + [(0, text[cursor:])])
    assert number == 20
    return rows


def passage_block(parts, answers, pdf=False):
    spans = []
    for number, word in parts:
        if not number:
            spans.append(ESC(word))
            continue
        if pdf:
            value = (f'<span backColor="#ffeb73"><b><u>{ESC(word)}</u></b></span>'
                     if answers else "_" * max(10, len(word) + 2))
            spans.append(f'<font size="8"><b>({number})</b></font>&#160;{value}')
        else:
            value = (f'<mark class="cloze-answer"><strong><u>{ESC(word)}</u></strong></mark>'
                     if answers else f'<span class="cloze-line" style="width:{max(10,len(word)+2)}ch" role="img" aria-label="{number}번 빈칸">&nbsp;</span>')
            spans.append(f'<span class="cloze-slot" data-question="{number}"><sup class="cloze-number">({number})</sup>{value}</span>')
    return "".join(spans)


def tf_item(number, row, answers):
    paragraph, statement, truth, explanation = row
    response = (f'<strong class="answer-label">{"TRUE" if truth else "FALSE"}</strong>'
                if answers else '<span class="answer-choice">T / F</span>')
    correction = (f'<p class="correction"><strong>Correction:</strong> {ESC(explanation)}</p>'
                  if answers and not truth else '')
    return (f'<li class="question-item" data-question="{number}" data-paragraph="{paragraph}"><div class="question-row">'
            f'<span class="question-number">{number}</span><p class="statement">{ESC(statement)}</p>{response}</div>{correction}</li>')


def style(name, size, leading, font="Helvetica", after=0, color="#222222"):
    return ParagraphStyle(name, fontName=font, fontSize=size, leading=leading, spaceAfter=after, textColor=HexColor(color))


def make_pdf(path, label, side, count, passages, statements, answers):
    doc = SimpleDocTemplate(str(path), pagesize=A4, title=f"{TITLE} - {label} - {side}", author="School Textbook Material",
                            leftMargin=13*mm, rightMargin=13*mm, topMargin=14*mm, bottomMargin=14*mm)
    flow = []
    def line(content, fmt):
        flow.append(Paragraph(content, fmt))
    line("HIGH SCHOOL 2 / SUPPLEMENTAL READING", style("grade", 9, 12, after=6, color="#536d5c"))
    line(TITLE, style("title", 18, 21, "Times-Bold", after=7, color="#244e42"))
    line(f"{label}   |   {side}  ·  Paragraphs 1–3", style("side", 10, 14, "Helvetica-Bold", after=12))
    if count:
        line(f"Name: ____________________ &nbsp;&nbsp; Date: ______________ &nbsp;&nbsp; Score: ____ / {count}",
             style("fields", 9, 13, after=15))
    if statements:
        directions = "Highlighted answers include a correction for each false statement." if answers else "Decide whether each statement is true or false according to the passage. Circle T or F."
        line(directions, style("directions", 9, 12, after=9))
        line("PARAGRAPHS 1–3", style("section", 9, 12, "Helvetica-Bold", after=10, color="#536d5c"))
        for number, (_, statement, truth, correction) in enumerate(statements, 1):
            token = (f'<span backColor="#ffeb73"><b>{"TRUE" if truth else "FALSE"}</b></span>' if answers else "T / F")
            line(f'<b>{number}.</b>&nbsp; {ESC(statement)} &nbsp;&nbsp; {token}', style("statement", 11, 16))
            if answers and not truth:
                line(f'<b>Correction:</b> {ESC(correction)}', style("correct", 9.5, 13, color="#854331"))
            flow.append(Spacer(1, 16))
    else:
        for n, parts in enumerate(passages, 1):
            line(f"PARAGRAPH {n}", style("section", 9, 12, "Helvetica-Bold", after=4, color="#536d5c"))
            line(passage_block(parts, answers, pdf=True), style("passage", 11, 17, after=14))
    doc.build(flow)
    if doc.page != 1:
        raise ValueError(f"{path.name} did not fit one A4 sheet")


def build(slug, label, *, passages=(), statements=(), count=0):
    test = bool(count)
    sides = ["questions", "answers"] if test else ["passage"]
    css = (["true-false/the-value-of-lies/worksheet.css", "the-value-of-lies/print.css", "true-false/hold-out-on-handouts/print-fit.css"]
           if statements else [HANDOUTS + "worksheet.css", HANDOUTS + "readability.css"])
    links = '<link rel="stylesheet" href="/materials/blank-test/tabs.css">'
    for i, sheet in enumerate(css):
        media = ' media="print"' if statements and i else ''
        links += f'<link rel="stylesheet"{media} href="{PUBLIC}{sheet}">'
    header = (f'<header class="toolbar"><a href="{BACK}">← 고2 · Supplemental Reading</a>'
              f'<strong>{TITLE} · {label}</strong></header>')
    panels, controls = [], []
    for side in sides:
        answers = side == "answers"
        side_label = {"answers":"Answer Key", "questions":"Question Sheet", "passage":"Reading Passage"}[side]
        pdf = slug + ("-" + side if test else "") + ".pdf"
        print_label = {"answers":"정답 인쇄", "questions":"문제 인쇄", "passage":"본문 인쇄"}[side]
        make_pdf(DEST / pdf, label, side_label, count, passages, statements, answers)
        hidden = " hidden" if answers else ""
        controls.append(f'<div class="blank-tabs-print" data-blank-controls="{side}"{hidden}><a class="print-link" data-sheet-print href="{pdf}">{print_label}</a> <a class="pdf-save" href="{pdf}" download>PDF 저장</a></div>')
        fields = (f'<div class="student-fields"><span>Name: ____________________</span><span>Date: ______________</span><span>Score: ____ / {count}</span></div>' if test else '')
        if statements:
            directions = ('Highlighted labels show the answers. False statements include a correction.' if answers else
                          'Decide whether each statement is true or false according to the passage. Circle T or F.')
            body = ('<p class="directions">'+directions+'</p><section class="question-group"><h2>PARAGRAPHS 1–3</h2><ol>' +
                    ''.join(tf_item(i, q, answers) for i,q in enumerate(statements,1))+'</ol></section>')
        else:
            body = '<div class="passage-group">' + ''.join(
                f'<section class="paragraph" data-paragraph="{n}"><h2>PARAGRAPH {n}</h2><p class="passage">{passage_block(p, answers)}</p></section>'
                for n,p in enumerate(passages,1))+'</div>'
        article = (f'<article class="paper" lang="en"><header class="sheet-heading"><div class="eyebrow">HIGH SCHOOL 2 / SUPPLEMENTAL READING</div>'
                   f'<h1>{TITLE}</h1><div class="sheet-subtitle"><span>{label} · Paragraphs 1–3</span><span>{side_label}{f" / {count} questions" if test else ""}</span></div></header>'
                   f'{fields}{body}<footer class="sheet-footer"><span>School Textbook Material</span><span>{label} / {side_label}</span></footer></article>')
        panels.append(f'<section class="blank-document-panel" id="blank-document-{side}" role="tabpanel" aria-labelledby="blank-tab-{side}"{hidden}>{article}</section>' if test else article)
    tabs = ""
    if test:
        tabs = ('<div role="tablist" aria-label="문제와 정답 선택">' +
                ''.join(f'<button type="button" role="tab" id="blank-tab-{s}" aria-selected="{str(s=="questions").lower()}" aria-controls="blank-document-{s}">{t}</button> ' for s,t in zip(sides,["문제","정답"])) + '</div>')
    script = '<script src="/materials/blank-test/tabs.js" defer></script>' if test else ''
    (DEST/(slug+".html")).write_text(
        f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
        f'<title>{label} · {TITLE}</title>{links}<link rel="stylesheet" href="controls.css"></head><body>{header}'
        f'<div class="blank-tabs-shell"><div class="blank-tabs-toolbar">{tabs}{"".join(controls)}</div><main>{"".join(panels)}</main></div>'
        f'{script}<script src="print.js" defer></script></body></html>')


DEST.mkdir(parents=True, exist_ok=True)
build("passage", "Passage", passages=[[(0,p)] for p in SOURCE])
for index, targets in enumerate(DATA["blankTests"], 1):
    build(f"blank-{index}", f"Blank Test {index}", passages=split_passage(targets), count=20)
for index, rows in enumerate(DATA["trueFalseTests"], 1):
    assert [r[0] for r in rows] == [1,1,2,2,3,3] and sum(r[2] for r in rows)==3
    assert all(bool(r[3]) != r[2] for r in rows)
    build(f"true-false-{index}", f"True or False Set {index}", statements=rows, count=6)
