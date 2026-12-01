"""Render this lesson's fallback PDFs using the same HTML and CSS as native printing."""
from pathlib import Path
from urllib.parse import urlsplit

import fitz
from lxml import html
from weasyprint import HTML

PUBLIC = Path(__file__).resolve().parents[1] / 'public'
SETS = PUBLIC / 'materials/blank-test/are-geniuses-normal'
ORIGINAL = PUBLIC / 'materials/drive/material-b4e25a5b489cc1'


def write_print_pages(destination):
    with fitz.open(destination) as pdf:
        for number, page in enumerate(pdf, 1):
            asset = destination.with_name(f'{destination.stem}-{number}.svg')
            asset.write_text(page.get_svg_image(text_as_path=True))


def write_print_pdf(preview, destination):
    doc = html.parse(preview)
    fixed_layout = doc.xpath('//link[@href="set-2-print.css"]')
    # Typeset the original passage first. Browsers print the resulting fixed pages.
    for node in fixed_layout + doc.xpath('//img[@class="print-page-image"]'):
        node.getparent().remove(node)
    for link in doc.xpath('//link[@rel="stylesheet"]'):
        path = urlsplit(link.get('href')).path
        css = PUBLIC / path.lstrip('/') if path.startswith('/') else preview.parent / path
        link.set('href', css.as_uri())
    pdf = HTML(string=html.tostring(doc, encoding='unicode'), base_url=preview.as_uri()).render()
    if len(pdf.pages) != 2:
        raise ValueError(f'{preview.name} produced {len(pdf.pages)} pages instead of two')
    pdf.write_pdf(destination)
    if fixed_layout:
        write_print_pages(destination)


if __name__ == '__main__':
    for side in ('questions', 'answers'):
        write_print_pdf(ORIGINAL / f'print-preview-{side}.html', ORIGINAL / f'{side}.pdf')
        for number in (2, 3):
            write_print_pdf(SETS / f'set-{number}-print-{side}.html', SETS / f'set-{number}-{side}.pdf')
