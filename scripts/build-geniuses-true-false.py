"""Build the two Unit 9 Lesson 2 worksheets from the published Why Explore Space format."""
import json
from pathlib import Path
from urllib.parse import urlsplit

from lxml import etree, html
from weasyprint import HTML

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "public"
TEMPLATE = PUBLIC / "materials/true-false/why-explore-space"
DEST = PUBLIC / "materials/true-false/are-geniuses-normal"
TITLE = "Are Geniuses Normal?"
SETS = json.loads((ROOT / "scripts/data/geniuses-true-false.json").read_text())


def render(set_number, questions, side=None):
    stem = f"set-{set_number}"
    filename = stem + (f"-print-{side}" if side else "") + ".html"
    page = html.document_fromstring((TEMPLATE / filename).read_text())
    page.find(".//title").text = f"{TITLE} · True or False Set {set_number} | School Textbook Material"
    toolbar = page.find_class("toolbar")[0]
    toolbar.find("strong").text = f"{TITLE} · True or False Set {set_number}"
    if not side:
        back = toolbar.find("a")
        back.set("href", "/?grade=2&unit=9&lesson=2#unit-9")
        back.text = "← High School 2 · Unit 9 · Lesson 2"

    if side != "questions":
        etree.SubElement(page.find("head"), "link", rel="stylesheet",
                         href="/materials/true-false/are-geniuses-normal/answer-key.css")

    for sheet in page.find_class("paper"):
        key = bool(sheet.find_class("answer-label"))
        sheet.find(".//h1").text = TITLE
        sheet.find_class("eyebrow")[0].text = "HIGH SCHOOL 2 / UNIT 9 / LESSON 2"
        sheet.find_class("sheet-footer")[0][0].text = f"School Textbook Material / {TITLE}"
        if key:
            sheet.classes.add("answer-key")
            sheet.find_class("directions")[0].text = "Each false statement has a correction with its paragraph number."
        for group, label in zip(sheet.find_class("question-group"), ["1-4", "5-8"], strict=True):
            group.set("aria-label", f"Paragraphs {label}")
            group.find("h2").text = f"PARAGRAPHS {label}"
        for row, (paragraph, statement, answer, correction) in zip(sheet.find_class("question-item"), questions, strict=True):
            row.set("data-paragraph", str(paragraph))
            row.find_class("statement")[0].text = statement
            for template_note in row.find_class("correction"):
                template_note.drop_tree()
            if key:
                row.find_class("answer-label")[0].text = "TRUE" if answer else "FALSE"
                if not answer:
                    note = etree.SubElement(row, "p", {"class": "correction"})
                    label = etree.SubElement(note, "strong")
                    label.text = f"Paragraph {paragraph}."
                    label.tail = " " + correction

    for link in page.xpath("//a[@download]"):
        link.set("download", link.get("download").replace("Why Explore Space", "Are Geniuses Normal"))
    for link in page.xpath("//link[@href='print-controls.css']"):
        link.set("href", "/materials/true-false/why-explore-space/print-controls.css")
    for script in page.xpath("//script[starts-with(@src,'worksheet-print.js')]"):
        script.set("type", "module")
        script.set("src", "/materials/native-print.mjs")

    if not side:
        toolbar = page.find_class("blank-tabs-toolbar")[0]
        for print_link in toolbar.find_class("print-link"):
            print_link.drop_tree()
        button = html.Element("button", type="button", **{"class": "sheet-print", "data-school-print": "",
            "data-print-questions": f"{stem}-questions.pdf", "data-print-answers": f"{stem}-answers.pdf"})
        button.text = "Print"
        toolbar.append(button)
    else:
        page.xpath("//button[@data-print-sheet]")[0].set("data-print-file", f"{stem}-{side}.pdf")
    (DEST / filename).write_bytes(html.tostring(page, encoding="utf-8", doctype="<!doctype html>"))

    if side:
        for link in page.xpath("//link[@rel='stylesheet']"):
            path = urlsplit(link.get("href")).path
            link.set("href", (PUBLIC / path.lstrip("/")).as_uri())
        printed = HTML(string=html.tostring(page, encoding="unicode"), base_url=DEST.as_uri() + "/").render()
        assert len(printed.pages) == 1, f"{filename} must fit on one A4 page"
        printed.write_pdf(DEST / f"{stem}-{side}.pdf")


if __name__ == "__main__":
    DEST.mkdir(parents=True, exist_ok=True)
    for number, questions in enumerate(SETS, 1):
        assert len(questions) == 10 and sum(answer for _, _, answer, _ in questions) == 5
        assert all(bool(note) != answer for _, _, answer, note in questions)
        assert [p <= 4 for p, _, _, _ in questions] == [True] * 5 + [False] * 5
        for side in (None, "questions", "answers"):
            render(number, questions, side)
