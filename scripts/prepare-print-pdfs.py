from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup
from weasyprint import HTML, CSS
import logging
logging.getLogger('weasyprint').setLevel(logging.ERROR)
root=Path(__file__).resolve().parents[1]
base=root/'public'
extra=CSS(string='@media print{[hidden]{display:none!important}.toolbar,.blank-tabs-toolbar,.blank-test-toolbar,.blank-test-intro,.blank-section-heading{display:none!important}}')
def generate(path):
 text=path.read_text()
 if 'window.print' not in text and 'blank-test/tabs.js' not in text and 'print-pdf-link' not in text:return 0
 soup=BeautifulSoup(text,'html.parser')
 paired=soup.select_one('#blank-document-questions') is not None
 for part in (['questions','answers'] if paired else ['print']):
  doc=BeautifulSoup(text,'html.parser')
  if paired:
   for name in ['questions','answers']:
    panel=doc.select_one('#blank-document-'+name)
    if name==part:panel.attrs.pop('hidden',None)
    else:panel['hidden']=''
  HTML(string=str(doc),base_url=str(path.parent)+'/').write_pdf(path.with_name(part+'.pdf'),stylesheets=[extra])
 return 1
with ThreadPoolExecutor(max_workers=6) as pool:
 print('Generated printable PDFs for',sum(pool.map(generate,base.rglob('*.html'))),'documents')
