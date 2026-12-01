"""Format existing Blank Test answer keys in their question passages.

Questions and original downloads are never rewritten. Existing keyed answers
are used verbatim; an unverified source answer stays explicitly unverified.
Run without --write to validate and report the proposed transformations.
"""
from pathlib import Path
from copy import deepcopy
from collections import Counter
import argparse, html, json, re
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
NUMBER = re.compile(r'\(\s*(\d+[a-z]?)\s*\)')
CSS_LINK = '<link rel="stylesheet" href="/materials/blank-test/answer-passages.css?v=1">'

def selected_materials():
    paired = set(json.loads((ROOT/'app/paired-blank-test-answers.json').read_text()))
    return [m for m in json.loads((ROOT/'app/imported-documents.json').read_text())
            if m['id'] not in paired
            and re.search(r'\b(?:blanks?|balnk)(?=\b|\d)|뚫기', m['title'], re.I)
            and not re.search(r'\b(?:summary|answers?|asnwer)(?=\b|\d)|정답|답지', m['title'], re.I)
            and not re.search(r'^(?:textt?\s*-\s*blank|blank\s+how do we test$)', m['title'].strip(), re.I)]

def panel_span(text, identifier):
    start = re.search(r'<section\b[^>]*\bid="'+re.escape(identifier)+r'"[^>]*>', text)
    assert start, identifier
    depth = 1
    for tag in re.finditer(r'</?section\b[^>]*>', text[start.end():]):
        depth += -1 if tag.group().startswith('</') else 1
        if depth == 0:
            return start.start(), start.end()+tag.end()
    raise ValueError('Unclosed panel '+identifier)

def replace_panel(text, panel):
    start, end = panel_span(text, 'blank-document-answers')
    return text[:start]+str(panel)+text[end:]

def attach_styles(text):
    if CSS_LINK in text:
        return text
    if '</head>' in text:
        return text.replace('</head>', CSS_LINK+'</head>', 1)
    # Original imported previews use HTML's implicit head element.
    return text.replace('<header', CSS_LINK+'<header', 1)

def clean_answer(value):
    value = value.strip(' \n\t|,.;')
    note = ''
    match = re.search(r'\s+\((?!UBI\b)([^()]*)\)\s*$', value)
    if match:
        note = match.group(1)
        value = value[:match.start()].rstrip()
    return value, note

def key_groups(panel):
    groups = {}
    if panel.select('.blank-recovered-key'):
        for ol in panel.select('ol'):
            heading = ol.find_previous_sibling('h3')
            name = heading.get_text(' ', strip=True) if heading else 'default'
            if not re.match(r'Paragraph\s*\d+', name, re.I) and name in ['Answer Key','Answers','Blank Test','Grammar Blank Test']:
                name = 'default'
            keys = {}
            for index, li in enumerate(ol.find_all('li', recursive=False), 1):
                number = str(li.get('value', index))
                marks = li.select('mark')
                if not marks:
                    keys[number] = (None, li.get_text(' ', strip=True))
                else:
                    keys[number] = clean_answer(marks[0].get_text())
                    extras = re.findall(r'\((\d+[a-z])\)', li.get_text())
                    assert len(extras) == len(marks)-1, str(li)
                    for extra, mark in zip(extras, marks[1:]):
                        keys[extra] = clean_answer(mark.get_text())
            groups[name] = keys
    else:
        # Joining paragraph contents retains words split across Word runs.
        text = '\n'.join(p.get_text() for p in panel.find_all('p'))
        matches = list(re.finditer(r'(?<![\w])(\d+)\s*[.\-]\s*', text))
        keys = {}
        for index, match in enumerate(matches):
            number = match.group(1)
            if number in keys:  # Some imported keys contain a duplicate copy.
                break
            end = matches[index+1].start() if index+1 < len(matches) else len(text)
            keys[number] = clean_answer(text[match.end():end])
        assert keys, text[:150]
        groups['default'] = keys
    return groups

def mark(value, number):
    return '<mark class="blank-answer-mark" data-answer-number="'+number+'"><u>'+html.escape(value)+'</u></mark>'

def fill_segment(segment, answer, number):
    # Parenthesized blank slots, optionally carrying a transition hint.
    slot = re.match(r'\s*\(\s*[_\s]+(?:/\s*transition)?\s*\)', segment, re.I)
    if not slot:
        slot = re.match(r'\s*_+(?:[ \t]+_+)*\)?', segment)
    if not slot:
        slot = re.match(r'\s*\(\s*_+(?:[ \t]+_+)*\s*\)?', segment)
    if slot:
        suffix = segment[slot.end():]
        return ' '+mark(answer, number)+(' ' if suffix[:1].isalnum() else '')+html.escape(suffix), 'blank'
    # Choice questions retain their choices, emphasizing the keyed answer.
    normalized = segment.replace('’', "'")
    normalized_answer = answer.replace('’', "'")
    candidates = list(re.finditer(r'(?<!\w)'+re.escape(normalized_answer)+r'(?!\w)', normalized, re.I))
    def option_prefix(choice):
        prefix = segment[:choice.start()].rsplit('/', 1)[-1]
        return prefix.strip(' (')
    choices = [c for c in candidates if c.start() < 100 and not option_prefix(c)]
    if not choices:
        choices = [c for c in candidates if c.start() < 100 and option_prefix(c).lower() in ['a','an','the']]
    choice = choices[0] if choices else None
    if choice:
        return html.escape(segment[:choice.start()])+mark(segment[choice.start():choice.end()], number)+html.escape(segment[choice.end():]), 'choice'
    # The source occasionally lists an inflected choice while the existing key
    # supplies the complete phrase. Keep that keyed form at the matching option.
    if answer in ['is burned', 'failures']:
        source_form = {'is burned':'burned','failures':'failure'}[answer]
        choice = re.search(r'(?<!\w)'+source_form+r'(?!\w)', segment)
        if choice and choice.start() < 50 and '/' in segment[:choice.start()]:
            return html.escape(segment[:choice.start()])+mark(answer, number)+html.escape(segment[choice.end():]), 'choice'
    # Empty spaces in source Word files sometimes follow an article.
    article_slot = re.match(r'(\s*(?:a|an|the)\s*)_+(?:[ \t]+_+)*', segment, re.I)
    if article_slot:
        return html.escape(article_slot.group(1).rstrip())+' '+mark(answer, number)+html.escape(segment[article_slot.end():]), 'article'
    article = re.match(r'\s*((?:a|an|the)\s{2,})', segment, re.I)
    if article:
        return html.escape(article.group())+mark(answer, number)+' '+html.escape(segment[article.end():]), 'article'
    spaces = re.match(r'\s*', segment)
    suffix = segment[spaces.end():]
    return ' '+mark(answer, number)+(' ' if suffix[:1].isalnum() else '')+html.escape(suffix), 'space'

def format_panel(soup, question, existing):
    full_passage = (len(existing.get_text()) > 1800 or
                    len(existing.get_text()) > 1000 and len(existing.get_text()) > .6*len(question.get_text()))
    if full_passage or existing.get('data-inline-answer-passage'):
        panel = deepcopy(existing)
        stats = {'kind':'existing-passage', 'answers':len(panel.select('mark.blank-answer-mark'))}
        for marked in panel.select('mark.blank-answer-mark'):
            if not marked.find('u'):
                underline = soup.new_tag('u')
                for child in list(marked.contents):
                    underline.append(child.extract())
                marked.append(underline)
    else:
        groups = key_groups(existing)
        panel = deepcopy(question)
        panel['id'] = 'blank-document-answers'
        panel['aria-labelledby'] = 'blank-tab-answers'
        panel['hidden'] = ''
        current = 'default' if 'default' in groups else next(iter(groups))
        counts = Counter()
        used, unresolved, methods = [], [], []
        for p in panel.find_all('p'):
            text = p.get_text()
            compact = re.sub(r'\s+', '', text).lower()
            for group in groups:
                if compact == re.sub(r'\s+', '', group).lower() or (not group.lower().startswith('paragraph') and re.search(r'\bby\s+'+re.escape(group)+r'\s*$', text, re.I)):
                    current = group
            matches = list(NUMBER.finditer(text))
            if not matches:
                continue
            replacements = [html.escape(text[:matches[0].end()])]
            notes = []
            for n, match in enumerate(matches):
                number = match.group(1)
                keys = groups[current]
                assert number in keys, (current, number, text[:150])
                answer, note = keys[number]
                segment = text[match.end():matches[n+1].start() if n+1 < len(matches) else len(text)]
                if answer is None:
                    unresolved.append((current, number))
                    slot = re.match(r'\s*_+', segment)
                    assert slot, segment
                    replacements.append(html.escape(segment[:slot.end()])+'<span class="blank-unverified"> [정답 확인 필요]</span>'+html.escape(segment[slot.end():]))
                else:
                    rendered, method = fill_segment(segment, answer, number)
                    replacements.append(rendered)
                    used.append((current, number, answer))
                    methods.append((current, number, method))
                    if note:
                        notes.append(number+'. '+note)
                counts[(current, number)] += 1
                if n+1 < len(matches):
                    replacements.append(html.escape(matches[n+1].group()))
            p.clear()
            p.append(BeautifulSoup(''.join(replacements), 'html.parser'))
            if notes:
                note_p = soup.new_tag('p', attrs={'class':'blank-answer-note'})
                note_p.string = ' · '.join(notes)
                p.insert_after(note_p)
        assert used
        # Detect accidental numbering/group mismatches before modifying files.
        assert not [key for key,count in counts.items() if count>1], counts
        stats = {'kind':'converted-list','answers':len(used),'unresolved':unresolved,'methods':methods}
        label = soup.new_tag('p', attrs={'class':'blank-answer-heading'})
        label.string = 'Answer Key'
        panel.insert(0, label)
    panel['data-inline-answer-passage'] = 'true'
    for p in panel.find_all('p'):
        if not p.get_text(strip=True) and not p.select('img,.pagebreak'):
            p['class'] = list(dict.fromkeys(p.get('class', [])+['blank-answer-spacer']))
        if re.fullmatch(r'\s*Paragraph\s*\d+\s*', p.get_text(), re.I):
            p['class'] = list(dict.fromkeys(p.get('class', [])+['answer-paragraph-heading']))
    return panel, stats

def process(write=False):
    report = []
    for index, material in enumerate(selected_materials()):
        path = ROOT/'public'/material['document']['href'].lstrip('/')
        text = path.read_text()
        soup = BeautifulSoup(text, 'html.parser')
        questions = soup.select_one('#blank-document-questions')
        answers = soup.select_one('#blank-document-answers')
        assert questions and answers, material['title']
        try:
            panel, stats = format_panel(soup, questions, answers)
            updated = replace_panel(text, panel)
            updated = attach_styles(updated)
            q_start, q_end = panel_span(text, 'blank-document-questions')
            u_start, u_end = panel_span(updated, 'blank-document-questions')
            assert text[q_start:q_end] == updated[u_start:u_end]
            preview = path.with_name('print-preview-answers.html')
            panel.attrs.pop('hidden', None)
            printable = replace_panel(preview.read_text(), panel)
            printable = attach_styles(printable)
            if write:
                path.write_text(updated)
                preview.write_text(printable)
            report.append({'index':index,'id':material['id'],'grade':material['grade'],'title':material['title'],**stats})
        except Exception as error:
            report.append({'index':index,'title':material['title'],'error':str(error)})
    return report

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--write', action='store_true')
    parser.add_argument('--report')
    args = parser.parse_args()
    report = process(args.write)
    if args.report:
        Path(args.report).write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')
    for row in report:
        print(row['index'], row['title'], row.get('error') or f"{row['kind']}: {row['answers']} answers, {len(row.get('unresolved',[]))} unverified")
    if any('error' in row for row in report):
        raise SystemExit(1)
