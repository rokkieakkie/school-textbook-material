"""Import original Word lesson materials into same-site printable previews.
Arguments: metadata JSON, downloaded source directory, grade.
The original Word files are retained byte for byte for download.
"""
import json,re,sys,shutil,html,posixpath,collections
from itertools import groupby
from pathlib import Path
from zipfile import ZipFile
from restore_general_test_numbering import AUTOMATION_EXAM_ID, original_paragraphs, test_pairs
from xml.etree import ElementTree as E
site=Path(__file__).resolve().parents[1]
meta=json.loads(Path(sys.argv[1]).read_text());source=Path(sys.argv[2]);grade=int(sys.argv[3])
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships','v':'urn:schemas-microsoft-com:vml'}
W='{'+ns['w']+'}';R='{'+ns['r']+'}'
mapping2={'1cK5Veff9kQflNr4-Z_lhSYGfyzsTqBpR':(1,2),'1BpkJ6O_t1BSw_gKDfov-4P_XWJLI_aZZ':(2,2),'106o8IljPOLOcfp_jCUycU83lEYW61LX0':(1,1),'1evQ2cos7baqm7Z9aqFWM1Cn--Ic_101l':(9,2),'16O0IOmFk3KEp7bQTip7VI34gQIDKKGTD':(11,2),'1z2UtEe0_v9ePii3_CCAvTCc1QVHudWq8':(3,2),'1A1YdI21n5ch9UnxCaKK7IU07gB0e-kBI':(12,2),'10LhYrA0k8RoaOwXcKVNZxSX4MOxovCbo':(3,1),'1J6o5Jt0UPLRzPCoya2ghIlkeKggxpRmF':(7,1),'1xES6_PJVqoHjqEkNkeOxEf3zEeLsfyCo':(2,1),'1ZmMRYtO7889kV-B6RUBkmrudqpwnZsH0':(4,1),'15JxNnyxxEY4HQWhu4FtwJ_az8CJHMjRj':(6,2),'1eAEQEpElTUJGBif6_KHyio5d4OBqA7ln':(5,1),'1-bkrtrGRNu6uCREc_975ExP8qVx-qewp':(8,2),'1eBSJnkQHJtl4o-zeigLE6sPeyYRtIpDO':(6,1),'18NSr1CadOq8HZ2V91DShagQtLD8Od2MQ':(7,2),'1TLc3qNEcTC12FW90QMfZGLO5neDrOCeO':(8,1),'1NpYzW3sp8z-NhtrSzwWXwZPB68L0o1TG':(9,1)}
mapping1={'1667vpo9pv5g9umJgFb2yXJVhsCH4pHb_':(1,2),'1vmjt2GgIvYvHsgQbqydwitLC0MYiJaBc':(10,1),'1T7UEkMzKi3xmjs1rtVfBowT1NpoMr5Gd':(11,2),'15WWcui66i-nTjFnpAEm-vnH35WFBKw4M':(2,2),'1LpvQzOZUXLf49W7s5Zt2i_5XYzOEdzds':(2,1),'1O4uyHzGlZX5J7L9Ghw_QdrSiM7ou2qUN':(3,2),'1xEDzlr-fKPdDklqa1IDfG2R_ZFm_LJxN':(4,1),'1n2gCcqEzJSQXmAXsZPsTM5ajqy7_z7YY':(3,1),'1NFxzLZ245kfS_eO_3P-W7DRjPbLQtw2k':(7,2),'14QJdJt-E2hmdystZ7oeiwrRy4g5QXFaO':(4,2),'1n7AUVh0FdgMc65xIYBuHJ--T084ivm4q':(6,1),'12uG6wf5TvwA3b_acIMEPZxwliB7rhgcM':(9,1),'1kKxol4sBFIQBOyhME1OmfUYuUSR1nrxd':(9,2),'1JXFQZ0sAwPK4OGJ2MzlQAIjI2e0HKYKz':(2,2),'1lLvND44YOjisXhPqbXQQt4DlKBTJvXva':(1,1),'1Ou_i_0l-ksB84QCRweb00q6-NfNYXB_d':(10,2),'1kUyssEnvgH-ikgXiE0U7V-GagEPjy-Zt':(12,1),'18-hwTyT9dofgqsyZ5TPYXpQoeSWv3O1i':(5,1),'1KwFkjf7WHWIU6OJWBh__twlRt293r-Ni':(6,2),'1wpl9Xd8DGyTyeL4CA4aO5BLf4GmW-183':(8,1),'1A8SUC4aMdaTEnjjr8aHf9yKev9PxNLNX':(8,2)}
css='''*{box-sizing:border-box}body{margin:0;background:#edf0e8;color:#222;font-family:Arial,sans-serif}.toolbar{position:sticky;top:0;background:#fafbf7;border-bottom:1px solid #dce3d3;padding:16px 24px;display:flex;gap:18px;align-items:center;flex-wrap:wrap;z-index:2}.toolbar a{color:#244e42;text-decoration:none;font-size:13px}.toolbar strong{margin-right:auto;color:#244e42}button{padding:10px 16px;border:0;border-radius:5px;background:#244e42;color:white;cursor:pointer}main{background:white;max-width:210mm;padding:15mm;margin:28px auto}p{font-size:11pt;line-height:1.65;margin:10px 0;white-space:pre-wrap;overflow-wrap:anywhere}.item{position:relative;padding-left:30px}.number{position:absolute;left:0}.word-bank{border:1px solid #888;padding:12px}table{border-collapse:collapse;width:100%;font-size:11pt;margin:15px 0}td{border:1px solid #bbb;padding:7px;vertical-align:top}td p{margin:4px 0}img{max-width:100%;height:auto}.empty{height:8px}@media(max-width:600px){main{padding:24px 18px}.toolbar{padding:12px;gap:12px}.toolbar strong{width:100%}}@page{size:A4;margin:15mm}@media print{body{background:white}.toolbar{display:none}main{max-width:none;padding:0;margin:0}p{break-inside:avoid}.pagebreak{break-before:page;display:block}thead{display:table-header-group}}'''
catalog_path=site/'app/imported-documents.json';catalog=json.loads(catalog_path.read_text()) if catalog_path.exists() else []
word_numbering_ids = {key.removeprefix('drive-') for pair in test_pairs()
                      for key in [pair['questionId'], *pair['answerIds']]} | {AUTOMATION_EXAM_ID}
for file in meta:
 if file.get('error'):raise ValueError(file['error'])
 unit,lesson=(file['unit'],file['lesson']) if 'unit' in file else (mapping2 if grade==2 else mapping1)[file['rootFolder']['id']]
 identifier=file['id'];dest=site/'public/materials/drive'/identifier;dest.mkdir(parents=True,exist_ok=True)
 original=source/(identifier+'.docx')
 if original.stat().st_size==0:
  print('Skipped empty source file:',file['title']);continue
 shutil.copyfile(original,dest/'original.docx')
 with ZipFile(original) as z:
  root=E.fromstring(z.read('word/document.xml'));body=root.find('w:body',ns)
  rels={}
  if 'word/_rels/document.xml.rels' in z.namelist():rels={r.get('Id'):posixpath.normpath(posixpath.join('word',r.get('Target'))) for r in E.fromstring(z.read('word/_rels/document.xml.rels'))}
  markers = iter(label for _, label in original_paragraphs(z) if label is not None) if identifier in word_numbering_ids else None
  counters=collections.Counter();source_text=[];rendered_text=[];image_count=[0]
  def paragraph(p):
   pr=p.find('w:pPr',ns);default=pr.find('w:rPr',ns) if pr is not None else None
   content=[];text=''.join(t.text or '' for t in p.findall('.//w:t',ns));source_text.append(text)
   for run in p.iter(W+'r'):
    rp=run.find('w:rPr',ns);styles=[]
    for tag,style in [('b','font-weight:700'),('i','font-style:italic'),('u','text-decoration:underline'),('strike','text-decoration:line-through')]:
     el=rp.find('w:'+tag,ns) if rp is not None else None
     if el is None and default is not None:el=default.find('w:'+tag,ns)
     if el is not None and el.get(W+'val','1') not in ('0','false','none'):styles.append(style)
    if rp is not None:
     co=rp.find('w:color',ns);hi=rp.find('w:highlight',ns)
     if co is not None and re.fullmatch('[0-9a-fA-F]{6}',co.get(W+'val','')):styles.append('color:#'+co.get(W+'val'))
     if hi is not None and re.fullmatch('[a-zA-Z]+',hi.get(W+'val','')):styles.append('background:'+hi.get(W+'val'))
    rt=''
    for node in run:
     if node.tag==W+'t':rt+=html.escape(node.text or '');rendered_text.append(node.text or '')
     elif node.tag==W+'tab':rt+='    '
     elif node.tag==W+'br':rt+='<span class="pagebreak"></span>' if node.get(W+'type')=='page' else '<br>'
    content.append('<span style="'+';'.join(styles)+'">'+rt+'</span>')
    for node in list(run.findall('.//a:blip',ns))+list(run.findall('.//v:imagedata',ns)):
     rid=node.get(R+'embed',node.get(R+'id'));target=rels.get(rid)
     if target in z.namelist():
      image_count[0]+=1;name='image-'+str(image_count[0])+Path(target).suffix;(dest/name).write_bytes(z.read(target));content.append('<img src="'+name+'" alt="원본 자료 그림">')
   prefix='';cls='paragraph'
   if pr is not None:
    number=pr.find('w:numPr/w:numId',ns)
    if number is not None:
     if markers is not None:
      label=next(markers)
     else:
      key=number.get(W+'val');counters[key]+=1;label=str(counters[key])+'.'
     prefix='<span class="number">'+html.escape(label)+'</span>';cls='item'
    if pr.find('w:pBdr',ns) is not None:cls='word-bank'
   if not text and not image_count[0] and not ''.join(content).strip():cls='empty'
   return '<p class="'+cls+'">'+prefix+''.join(content)+'</p>'
  def blocks(parent):
   out=[]
   for node in parent:
    if node.tag==W+'p':out.append(paragraph(node))
    elif node.tag==W+'tbl':
     out.append('<table>')
     for row in node.findall('w:tr',ns):
      out.append('<tr>')
      for cell in row.findall('w:tc',ns):out.append('<td>'+blocks(cell)+'</td>')
      out.append('</tr>')
     out.append('</table>')
    elif node.tag in (W+'sdt',W+'sdtContent',W+'customXml'):out.append(blocks(node))
   return ''.join(out)
  passage_styles=''
  if identifier==AUTOMATION_EXAM_ID:
   # Word joins adjacent paragraphs with matching borders in this exam passage.
   passage_styles='<link rel="stylesheet" href="passage.css?v=2">'
   sections=[]
   for bordered, group in groupby(body, key=lambda node: node.find('w:pPr/w:pBdr',ns) is not None):
    nodes=list(group)
    section=blocks(nodes)
    if bordered and len(nodes)>1:
     section=section.replace('<p class="word-bank">','<p class="paragraph">')
     section='<div class="general-passage-group">'+section+'</div>'
    sections.append(section)
   markup=''.join(sections)
  else:
   markup=blocks(body)
  assert ''.join(source_text)==''.join(rendered_text),file['title']+' lost text'
 title=re.sub(r'\.docx$','',file['title'],flags=re.I)
 page='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+html.escape(title)+'</title><style>'+css+'</style><header class="toolbar"><a href="/?grade='+str(grade)+'&unit='+str(unit)+'&lesson='+str(lesson)+'#unit-'+(str(unit) or 'other')+'">← 고'+str(grade)+' · Unit '+str(unit)+' · Lesson '+str(lesson)+'</a><strong>'+html.escape(title)+'</strong><a href="original.docx" download="'+html.escape(file['title'],quote=True)+'">원본 Word 다운로드</a><button type="button" data-browser-print>인쇄</button></header><main>'+markup+'</main><script src="/materials/print.js?v=14" defer></script></html>'
 (dest/'index.html').write_text(page.replace('</style>','</style>'+passage_styles,1))
 material={'id':'drive-'+identifier,'title':title,'grade':grade,'unit':str(unit),'lesson':str(lesson),'filename':file['title'],'size':original.stat().st_size,'created_at':'2026-11-14T00:00:00+09:00','document':{'href':'/materials/drive/'+identifier+'/index.html','description':'원본 자료 · 인쇄 · Word 다운로드'}}
 catalog=[x for x in catalog if x['id']!=material['id']];catalog.append(material)
catalog_path.write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n')
print('Imported',len(meta),'Word files for grade',grade,'with original text, tables, images and downloads.')
