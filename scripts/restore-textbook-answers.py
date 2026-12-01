"""Recover the original PPTX answer shapes without changing textbook images.

Usage: python scripts/restore-textbook-answers.py SOURCE_DIRECTORY
"""
import json
import sys
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E

NS = {'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
      'a': 'http://schemas.openxmlformats.org/drawingml/2006/main'}
catalog = Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).resolve().parents[1] / 'app/onpoint-book.json'
books = json.loads(catalog.read_text())
totals = Counter()

def box(element):
    xf = element.find('p:spPr/a:xfrm', NS)
    off, ext = xf.find('a:off', NS), xf.find('a:ext', NS)
    return [float(off.get('x')), float(off.get('y')), float(ext.get('cx')), float(ext.get('cy'))]

def color(parent, theme, fallback='none'):
    if parent is None or parent.find('a:noFill', NS) is not None:
        return fallback
    solid = parent.find('a:solidFill', NS)
    if solid is None:
        return fallback
    child = next(iter(solid), None)
    if child is None:
        return fallback
    name = E.QName(child).localname
    if name == 'srgbClr':
        value = child.get('val')
    elif name == 'schemeClr':
        aliases = {'tx1': 'dk1', 'tx2': 'dk2', 'bg1': 'lt1', 'bg2': 'lt2'}
        value = theme.get(aliases.get(child.get('val'), child.get('val')), '000000')
    elif name == 'sysClr':
        value = child.get('lastClr', '000000')
    else:
        return fallback
    rgb = [int(value[i:i+2], 16) for i in (0, 2, 4)]
    for modifier in child:
        kind, amount = E.QName(modifier).localname, int(modifier.get('val', '100000')) / 100000
        if kind == 'lumMod': rgb = [round(v * amount) for v in rgb]
        elif kind == 'lumOff': rgb = [round(v + 255 * amount) for v in rgb]
    return '#' + ''.join(f'{max(0,min(255,v)):02x}' for v in rgb)

for book in books:
    with ZipFile(Path(sys.argv[1]) / (book['sourceFileId'] + '.pptx')) as z:
        theme_root = E.fromstring(z.read('ppt/theme/theme1.xml'))
        theme = {}
        for node in theme_root.find('a:themeElements/a:clrScheme', NS):
            child = next(iter(node))
            theme[E.QName(node).localname] = child.get('lastClr', child.get('val', '000000'))
        for page in book['pages']:
            assert len(page['sourceSlides']) == len(page['fragments'])
            for slide_number, fragment in zip(page['sourceSlides'], page['fragments']):
                root = E.fromstring(z.read(f'ppt/slides/slide{slide_number}.xml'))
                tree = root.find('p:cSld/p:spTree', NS)
                shapes = [e for e in tree if E.QName(e).localname in ('sp', 'cxnSp')]
                if not shapes:
                    continue
                pictures = [e for e in tree if E.QName(e).localname == 'pic']
                picture_paths = [fragment['image']] + [p['image'] for p in fragment['overlays']]
                assert len(pictures) == len(picture_paths)
                bounds = [box(e) for e in pictures + shapes]
                left = min(b[0] for b in bounds)
                top = min(b[1] for b in bounds)
                right = max(b[0] + b[2] for b in bounds)
                bottom = max(b[1] + b[3] for b in bounds)
                width, height = right-left, bottom-top

                def placement(b):
                    return dict(left=round(100*(b[0]-left)/width,6), top=round(100*(b[1]-top)/height,6),
                                width=round(100*b[2]/width,6), height=round(100*b[3]/height,6))

                layer = {'aspectRatio': width/height, 'pictures': [], 'shapes': []}
                for pic, path in zip(pictures, picture_paths):
                    crop = pic.find('p:blipFill/a:srcRect', NS)
                    edges = {k: float(crop.get(k, 0))/100000 if crop is not None else 0 for k in ('l','t','r','b')}
                    layer['pictures'].append({**placement(box(pic)), 'image': path,
                        'crop': dict(left=-100*edges['l']/(1-edges['l']-edges['r']),
                                     top=-100*edges['t']/(1-edges['t']-edges['b']),
                                     width=100/(1-edges['l']-edges['r']), height=100/(1-edges['t']-edges['b']))})
                for element in shapes:
                    pr = element.find('p:spPr', NS)
                    xf, geometry = pr.find('a:xfrm', NS), pr.find('a:prstGeom', NS)
                    kind = geometry.get('prst')
                    assert kind in ('rect','ellipse','line'), kind
                    ln = pr.find('a:ln', NS)
                    shape = {**placement(box(element)), 'kind': kind, 'fill': color(pr,theme),
                             'stroke': color(ln,theme), 'strokeWidth': float(ln.get('w',12700))/width*100 if ln is not None else 0,
                             'flipH': xf.get('flipH') == '1', 'flipV': xf.get('flipV') == '1'}
                    body = element.find('p:txBody', NS)
                    if body is not None:
                        bp = body.find('a:bodyPr', NS)
                        shape['anchor'] = bp.get('anchor','t')
                        shape['padding'] = [float(bp.get(k,default))/width*100 for k,default in [('tIns',45720),('rIns',91440),('bIns',45720),('lIns',91440)]]
                        shape['paragraphs'] = []
                        for p in body.findall('a:p', NS):
                            pp, end = p.find('a:pPr', NS), p.find('a:endParaRPr', NS)
                            runs = []
                            default = pp.find('a:defRPr', NS) if pp is not None else None
                            for r in p:
                                if E.QName(r).localname == 'br':
                                    runs.append({'text':'\n','size':0,'color':'#ff0000','bold':False,'italic':False,'underline':False})
                                    continue
                                t = r.find('a:t', NS)
                                if t is None: continue
                                rp = r.find('a:rPr', NS)
                                def attr(name, fallback):
                                    for source in (rp, default, end):
                                        if source is not None and source.get(name) is not None: return source.get(name)
                                    return fallback
                                text_color = next((color(source,theme) for source in (rp,default,end) if source is not None and color(source,theme) != 'none'),'#ff0000')
                                runs.append({'text':t.text or '', 'size':float(attr('sz','2000'))*127/width*100,
                                             'color':text_color, 'bold':attr('b','0')=='1', 'italic':attr('i','0')=='1', 'underline':attr('u','none')!='none'})
                            if runs: shape['paragraphs'].append({'align':pp.get('algn','l') if pp is not None else 'l','runs':runs})
                    layer['shapes'].append(shape)
                    totals[kind] += 1
                fragment['answerLayer'] = layer
                totals['slides'] += 1
catalog.write_text(json.dumps(books, ensure_ascii=False, indent=2)+'\n')
print(dict(totals))
