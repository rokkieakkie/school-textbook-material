"""Regenerate the three printable answer sheets from the reader's graded answers."""
import json
import subprocess
from html import escape
from pathlib import Path

import fitz
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "public/materials/the-value-of-lies/blank-answers"
SOURCE = """import {blankTestParagraphsByNumber} from './app/lies-blank-test.ts';
console.log(JSON.stringify(blankTestParagraphsByNumber));"""
sets = json.loads(subprocess.check_output(
    ["node", "--import", "tsx", "--input-type=module", "-e", SOURCE], cwd=ROOT
))
DEST.mkdir(parents=True, exist_ok=True)
width, height = A4
margin = 13 * mm
body_width = width - 2 * margin


def answer_part(part):
    word = escape(part["text"])
    if "number" not in part:
        return word
    correct = f'<span backColor="#ffeb73"><b><u>{word}</u></b></span>'
    if "choices" in part:
        correct = "[ " + " / ".join(
            correct if c == part["text"] else escape(c) for c in part["choices"]
        ) + " ]"
    return f'<font size="8"><b>({part["number"]})</b></font>&#160;{correct}'


for number, paragraphs in sets.items():
    path = DEST / f"blank-test-{number}-answers.pdf"
    canvas = Canvas(str(path), pagesize=A4, invariant=1, pageCompression=1)
    canvas.setTitle(f"The Value of Lies - Blank Test {number} - Answer Key")
    top = height - margin
    canvas.setFillColor(HexColor("#48544d"))
    canvas.setFont("Helvetica", 9)
    canvas.drawString(margin, top - 8, "GRADE 2  /  UNIT 5  /  LESSON 1")
    canvas.setFont("Helvetica-Bold", 10)
    canvas.drawRightString(width - margin, top - 8, "ANSWER KEY")
    canvas.setFillColor(HexColor("#171b19"))
    canvas.setFont("Helvetica-Bold", 20)
    canvas.drawString(margin, top - 35, "The Value of Lies")
    canvas.setFont("Helvetica", 11)
    canvas.drawString(margin, top - 52, f"Blank Test {number}   |   20 Questions")
    canvas.setStrokeColor(HexColor("#68736b"))
    canvas.line(margin, top - 61, width - margin, top - 61)
    # Use the largest common body size that fits the complete passage on A4.
    for size in (11, 10.75, 10.5, 10.25, 10):
        style = ParagraphStyle("passage", fontName="Helvetica", fontSize=size, leading=size * 1.28)
        blocks = [Paragraph("".join(map(answer_part, parts)), style) for parts in paragraphs]
        heights = [block.wrap(body_width, height)[1] for block in blocks]
        if sum(heights) + 22 * len(blocks) <= top - 66 - margin:
            break
    else:
        raise ValueError(f"Blank Test {number} no longer fits one page")
    y = top - 66
    for index, (block, block_height) in enumerate(zip(blocks, heights), start=1):
        canvas.setFont("Helvetica-Bold", 8)
        canvas.setFillColor(HexColor("#4e5952"))
        canvas.drawString(margin, y - 9, f"Paragraph {index}")
        y -= 14 + block_height
        block.drawOn(canvas, margin, y)
        y -= 8
    canvas.showPage()
    canvas.save()
    # The site previews and prints the same typeset page as the downloadable PDF.
    with fitz.open(path) as pdf:
        path.with_suffix(".svg").write_text(pdf[0].get_svg_image(text_as_path=True))
