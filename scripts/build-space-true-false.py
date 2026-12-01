"""Build the Why Explore Space? tests using the published Value of Lies worksheet layout."""
from copy import deepcopy
import json
from pathlib import Path

from lxml import etree, html

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "public/materials/true-false"
REFERENCE = BASE / "the-value-of-lies"
DEST = BASE / "why-explore-space"
TITLE = "Why Explore Space?"
SETS = json.loads((ROOT / "scripts/data/space-true-false.json").read_text())


def render_sheet(sheet, questions, answers):
    label = "Answer Key" if answers else "Question Sheet"
    sheet.find(".//h1").text = TITLE
    sheet.find_class("eyebrow")[0].text = "HIGH SCHOOL 2 / UNIT 6 / LESSON 1"
    sheet.find_class("sheet-subtitle")[0][1].text = f"{label} / {len(questions)} questions"
    sheet.find_class("student-fields")[0][-1].text = f"Score: ____ / {len(questions)}"
    sheet.find_class("sheet-footer")[0][0].text = f"School Textbook Material / {TITLE}"

    groups = sheet.find_class("question-group")
    row_template = deepcopy(sheet.find_class("question-item")[0])
    for correction in row_template.find_class("correction"):
        row_template.remove(correction)
    number = 0
    for group, (first, last) in zip(groups, [(1, 3), (4, 7)]):
        group.set("aria-label", f"Paragraphs {first}-{last}")
        group.find("h2").text = f"PARAGRAPHS {first}-{last}"
        rows = group.find("ol")
        rows[:] = []
        rows.set("start", str(number + 1))
        for paragraph, statement, answer, correction in questions:
            if not first <= paragraph <= last:
                continue
            number += 1
            row = deepcopy(row_template)
            row.set("data-paragraph", str(paragraph))
            row.set("data-question", str(number))
            row.find_class("question-number")[0].text = str(number)
            row.find_class("statement")[0].text = statement
            if answers:
                row.find_class("answer-label")[0].text = "TRUE" if answer else "FALSE"
                if correction:
                    note = etree.SubElement(row, "p", {"class": "correction"})
                    prefix = etree.SubElement(note, "strong")
                    prefix.text = "Correction:"
                    prefix.tail = " " + correction
            rows.append(row)


def render_page(set_number, questions, side=None):
    filename = f"set-{set_number}" + (f"-print-{side}" if side else "") + ".html"
    page = html.document_fromstring((REFERENCE / filename).read_bytes(), parser=html.HTMLParser(encoding="utf-8"))
    page.find(".//title").text = f"{TITLE} · True or False Set {set_number} | School Textbook Material"
    for link in page.xpath("//link[starts-with(@href, 'worksheet.css')]"):
        link.set("href", "/materials/true-false/the-value-of-lies/" + link.get("href"))
    etree.SubElement(page.find("head"), "link", rel="stylesheet", media="print",
                     href="/materials/true-false/hold-out-on-handouts/print-fit.css?v=3")
    toolbar = page.find_class("toolbar")[0]
    toolbar.find("strong").text = f"{TITLE} · True or False Set {set_number}"
    for button in page.xpath("//button[@data-browser-print]"):
        controls = button.getparent()
        print_side = side or controls.get("data-blank-controls")
        pdf = f"set-{set_number}-{print_side}.pdf"
        if side is None:
            preview = f"set-{set_number}-print-{print_side}.html?print=1"
            link = etree.Element("a", {"class": "print-link", "href": preview, "data-print-preview": ""})
            link.text = button.text
            controls.replace(button, link)
        else:
            del button.attrib["data-browser-print"]
            button.set("data-print-sheet", "")
            notice = page.find_class("print-notice")[0]
            notice.text = "인쇄 창이 열리지 않으면 브라우저 메뉴에서 인쇄를 선택하세요. Mac은 ⌘P, Windows는 Ctrl+P입니다."
        download = etree.SubElement(controls, "a", href=pdf, download=f"Why Explore Space - Set {set_number} - {print_side}.pdf")
        download.text = "PDF 저장"
    etree.SubElement(page.find("body"), "script", src="worksheet-print.js?v=2", defer="defer")
    etree.SubElement(page.find("head"), "link", rel="stylesheet", href="print-controls.css")
    if side is None:
        back = toolbar.find("a")
        back.set("href", "/?grade=2&unit=6&lesson=1#unit-6")
        back.text = "← 고2 · Unit 6 · Lesson 1"
    for sheet in page.find_class("paper"):
        answers = bool(sheet.find_class("answer-label"))
        render_sheet(sheet, questions, answers)
    (DEST / filename).write_bytes(html.tostring(page, encoding="utf-8", doctype="<!doctype html>"))


if __name__ == "__main__":
    from urllib.parse import urlsplit
    from weasyprint import HTML

    DEST.mkdir(parents=True, exist_ok=True)
    for number, questions in enumerate(SETS, 1):
        assert len(questions) == 10 and sum(q[2] for q in questions) == 5
        assert all(bool(correction) != answer for _, _, answer, correction in questions)
        for side in (None, "questions", "answers"):
            render_page(number, questions, side)
            if side:
                source = DEST / f"set-{number}-print-{side}.html"
                document = html.document_fromstring(source.read_text())
                for link in document.xpath("//link[@rel='stylesheet']"):
                    path = urlsplit(link.get("href")).path
                    asset = ROOT / "public" / path.lstrip("/") if path.startswith("/") else DEST / path
                    link.set("href", asset.as_uri())
                HTML(string=html.tostring(document, encoding="unicode"), base_url=DEST.as_uri() + "/").write_pdf(
                    DEST / f"set-{number}-{side}.pdf"
                )
