"""Build the supplemental translation worksheet using the Why Explore Space? template."""
import json
import re
import subprocess
import tempfile
from copy import deepcopy
from html import escape
from pathlib import Path

from docx import Document
from docx.text.paragraph import Paragraph

ROOT = Path(__file__).resolve().parents[1]
MATERIALS = ROOT / "public/materials"
REFERENCE = MATERIALS / "drive/material-a476f2b4c34fb9"
DEST = MATERIALS / "supplemental/space"
source = json.loads((ROOT / "scripts/data/space-supplemental.json").read_text())
title = source["title"]
paragraphs = [re.split(r"(?<=[.!?])\s+(?=[A-Z])", text) for text in source["paragraphs"]]
assert [len(sentences) for sentences in paragraphs] == [3, 3, 3]

# Keep the reference document's styles, margins, and separate numbered lists.
doc = Document(REFERENCE / "original.docx")
originals = doc.paragraphs
headings = [p for p in originals if re.fullmatch(r"Paragraph\s+\d+", p.text.strip())]
first_items = [p for p in originals if p._p.pPr is not None and p._p.pPr.numPr is not None]
item_templates = {}
for item in first_items:
    item_templates.setdefault(item._p.pPr.numPr.numId.val, item)
doc._element.body.clear_content()


def append_like(template, value="", *, page_break=False):
    element = deepcopy(template._p)
    doc._element.body.insert_element_before(element, "w:sectPr")
    p = Paragraph(element, doc._body)
    p.clear().add_run(value)
    if page_break:
        p.paragraph_format.page_break_before = True
    return p


doc.core_properties.title = title + " · Trans"
append_like(originals[0], title)
append_like(originals[1])
sections = []
for i, (sentences, heading, template) in enumerate(zip(paragraphs, headings[:3], list(item_templates.values())[:3], strict=True), 1):
    append_like(heading, f"Paragraph {i}", page_break=i == 3)
    items = []
    for n, sentence in enumerate(sentences, 1):
        append_like(template, sentence)
        for _ in range(2):
            append_like(originals[4])
        items.append(f'<div class="trans-item"><p class="item"><span class="number">{n}.</span>{escape(sentence)}</p>'
                     '<p class="empty" aria-hidden="true"></p><p class="empty" aria-hidden="true"></p></div>')
    sections.append(f'<section aria-label="Paragraph {i}"><p class="paragraph">Paragraph {i}</p>{"".join(items)}</section>')
doc.save(DEST / "trans.docx")
with tempfile.TemporaryDirectory() as profile:
    subprocess.run(["soffice", "-env:UserInstallation=" + Path(profile).as_uri(), "--headless",
                    "--convert-to", "pdf", "--outdir", str(DEST), str(DEST / "trans.docx")], check=True)

# Use the same document toolbar, sheet styles and native print handler as the main lesson.
reference = (REFERENCE / "index.html").read_text()
style = re.search(r"<style>(.*?)</style>", reference, re.S).group(1)
html = f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>trans · {escape(title)}</title><style>{style}
@media print{{.trans-item{{break-inside:avoid}}section>.paragraph{{break-after:avoid}}section:nth-of-type(3){{break-before:page}}}}
</style><link rel="stylesheet" href="/materials/print-preview.css?v=2"></head><body>
<header class="toolbar"><a href="/?grade=2#supplemental-reading">← 고2 · Supplemental Reading</a>
<strong>trans · {escape(title)}</strong><a href="trans.docx" download>Word 다운로드</a>
<button type="button" data-browser-print data-print-file="trans.pdf" class="material-print-link">인쇄</button></header>
<main lang="en"><p class="paragraph">{escape(title)}</p><p class="empty" aria-hidden="true"></p>
{"".join(sections)}</main><script src="/materials/print.js?v=14" defer></script></body></html>'''
(DEST / "trans.html").write_text(html + "\n")
