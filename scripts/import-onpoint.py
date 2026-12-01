"""Import the unchanged page images from the supplied OP 2nd 2 decks.
The 16-slide publisher template divides each eight-page lesson consistently.
Read-only input is a directory of original PPTX files plus source-index.json.
"""
from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E
from PIL import Image
import json,io,re,posixpath,sys
root=Path(sys.argv[1]);site=Path(__file__).resolve().parents[1]
ns={'a':'http://schemas.openxmlformats.org/drawingml/2006/main','p':'http://schemas.openxmlformats.org/presentationml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
titles={
 '1-1':'Caring About What Others Think','1-2':"Don’t Go Along to Get Along",
 '2-1':'Sport or Art?','2-2':'For Fame and Fortune?',
 '3-1':'I Want to Be a Content Creator','3-2':'Media Coverage of Stars',
 '4-1':'Learning by Living','4-2':'Modern Intensive Parenting',
 '5-1':'The Value of Lies','5-2':'Liar, Liar',
 '6-1':'Why Explore Space?','6-2':'Red Planet Risks',
 '7-1':'What Do Gen Z Workers Want?','7-2':'How to Be an Attractive Employee',
 '8-1':'Thinking Twice About Schools','8-2':'Homeschooled Kids Miss Out',
 '9-1':'Creative People Are Different','9-2':'Are Geniuses Normal?',
 '10-1':'An Aging World','10-2':'Demographic Destiny',
 '11-1':'First Line of Defense','11-2':'A Case Against Animal Testing',
 '12-1':'Buy Locally?','12-2':'The Case for Local Food'}
# Page boundaries confirmed from section headings, continued paragraphs, and the
# supplied textbook scans (Unit 5 reading pp.74–75; Unit 6 reading pp.90–91).
groups=[[1],[2,3],[4,5],[6,7],[8,9],[10,11],[12,13],[14,15,16]]
sections=['도입 · Warm-up','읽기 전 · 어휘 미리보기','본문 1','본문 2','독해 문제 1','독해 문제 2','내용 정리 · 어휘 복습','비판적 사고 · 토론']
lessons=[]
for item in json.loads((root/'source-index.json').read_text()):
 match=re.search(r'On Point 2 - (\d+)-(\d+)',item['name'])
 if match: unit,lesson=map(int,match.groups())
 else: unit,lesson=7,2 if 'attractive' in item['name'] else 1
 slug=f'u{unit:02}-l{lesson:02}';dest=site/'public/materials/onpoint2'/slug;dest.mkdir(parents=True,exist_ok=True)
 fragments=[];answers=[]
 with ZipFile(root/(item['id']+'.pptx')) as z:
  for number in range(1,17):
   name=f'ppt/slides/slide{number}.xml';x=E.fromstring(z.read(name))
   rels=E.fromstring(z.read(f'ppt/slides/_rels/slide{number}.xml.rels'))
   rel={r.get('Id'):posixpath.normpath(posixpath.join('ppt/slides',r.get('Target'))) for r in rels}
   images=[]
   for j,pic in enumerate(x.xpath('//p:pic',namespaces=ns)):
    embed=pic.xpath('.//a:blip/@r:embed',namespaces=ns)[0];data=z.read(rel[embed]);im=Image.open(io.BytesIO(data));ext=im.format.lower().replace('jpeg','jpg')
    filename=f'fragment-{number:02}-{j+1}.{ext}';(dest/filename).write_bytes(data)
    transform=pic.find('p:spPr/a:xfrm',ns);offset=transform.find('a:off',ns);extent=transform.find('a:ext',ns)
    crop=pic.find('p:blipFill/a:srcRect',ns)
    images.append({'image':f'/materials/onpoint2/{slug}/{filename}','width':im.width,'height':im.height,'x':int(offset.get('x')),'y':int(offset.get('y')),'cx':int(extent.get('cx')),'cy':int(extent.get('cy')),'crop':dict(crop.attrib) if crop is not None else {}})
   base=images[0];fragment={k:base[k] for k in ('image','width','height')};fragment['overlays']=[];fragment['frame']=None
   if len(images)>1:
    left=min(im['x'] for im in images);top=min(im['y'] for im in images);w=max(im['x']+im['cx'] for im in images)-left;h=max(im['y']+im['cy'] for im in images)-top
    def layout(im):return {'left':(im['x']-left)/w*100,'top':(im['y']-top)/h*100,'width':im['cx']/w*100,'height':im['cy']/h*100}
    fragment['frame']={'aspectRatio':w/h,'base':layout(base)}
    fragment['overlays']=[{'image':im['image'],**layout(im)} for im in images[1:]]
   elif base['crop']:
    l,t,r,b=[int(base['crop'].get(k,0))/100000 for k in ('l','t','r','b')]
    fragment['frame']={'aspectRatio':base['width']*(1-l-r)/(base['height']*(1-t-b)),'base':{'left':-l/(1-l-r)*100,'top':-t/(1-t-b)*100,'width':100/(1-l-r),'height':100/(1-t-b)}}
   fragments.append(fragment)
   native=[''.join(p.xpath('.//a:t/text()',namespaces=ns)) for p in x.xpath('//p:sp//a:p',namespaces=ns)]
   answers.append([a for a in native if a.strip()])
 first=8+(unit-1)*16+(lesson-1)*8
 pages=[{'label':f'p. {first+i}','section':sections[i],'fragments':[fragments[n-1] for n in g],'answers':[a for n in g for a in answers[n-1]],'sourceSlides':g} for i,g in enumerate(groups)]
 lessons.append({'id':f'grade-2-unit-{unit}-lesson-{lesson}-textbook','unit':str(unit),'lesson':str(lesson),'title':titles[f'{unit}-{lesson}'],'filename':item['name'],'size':item['expected'],'sourceFileId':item['id'],'pages':pages})
lessons.sort(key=lambda d:(int(d['unit']),int(d['lesson'])))
assert len(lessons)==24
assert len({x['id'] for x in lessons})==24
assert sum(len(p['fragments']) for l in lessons for p in l['pages'])==384
(site/'app/onpoint-book.json').write_text(json.dumps(lessons,ensure_ascii=False,indent=2)+'\n')
print('Imported 24 lessons, 192 pages, 384 original slide fragments; 385 original images.')
