"""Review split-rule subnotes in the For Bhikkhunī deck: does the collection of
subnote English / Alternative English add up to the whole rule's field?

Report only. Writes reviews/english_overlap_review.md.
Run:  python scripts/review_english_overlap.py
"""
import json, urllib.request, re, html, difflib, pathlib, unicodedata

ENDPOINT = 'http://127.0.0.1:8766'
SOURCE = 'Pali Bhikkhun\u012b Patimokkha Memorizing'
TARGET = SOURCE + ' for Bhikkhun\u012b'
OUT = pathlib.Path(__file__).resolve().parent.parent / 'reviews' / 'english_overlap_review.md'


def call(action, **p):
    req = urllib.request.Request(ENDPOINT, data=json.dumps({'action': action, 'version': 6, 'params': p}).encode(), headers={'Content-Type': 'application/json'})
    r = json.loads(urllib.request.urlopen(req, timeout=120).read())
    return r['result']


def show(s):
    t = re.sub(r'[ \t]+', ' ', html.unescape(re.sub(r'<br\s*/?>', ' \u23ce ', re.sub(r'</?div[^>]*>', ' \u23ce ', s))).replace('\xa0', ' '))
    return t.replace('\u23ce  \u23ce', '\u23ce\u23ce').strip(' \u23ce')


def words(s):
    return re.findall(r"[\w\u2019'-]+", re.sub(r'\{[^}]*\}', '', html.unescape(re.sub(r'<[^>]+>', ' ', s)).replace('\xa0', ' ')).lower())


tn = {unicodedata.normalize('NFC', n['fields']['noID']['value']): {f: v['value'] for f, v in n['fields'].items()}
      for n in call('notesInfo', notes=call('findNotes', query=f'"deck:{TARGET}"'))}
sn = {unicodedata.normalize('NFC', n['fields']['noID']['value'])
      for n in call('notesInfo', notes=call('findNotes', query=f'"deck:{SOURCE}"'))}

groups = {}
for k in tn:
    m = re.match(r'(BI VIN PAT BI [A-Z]+ (?:\d+|CONCL))\.(\d+)$', k)
    if m:
        groups.setdefault(m.group(1), []).append((int(m.group(2)), k))


def src(k):
    return 'BI VIN PAT ' + k[14:]


lines = ['# English overlap review \u2014 "for Bhikkhun\u012b" deck', '',
         'Generated directly from Anki (AnkiConnect). For each split rule: does the English of the subnotes, read in order, equal the English of the whole rule?',
         '- **OK** = subnotes add up exactly. Listed in the summary only.',
         '- **REVIEW** = words repeated across subnotes, or missing/extra. Full text shown below. Some repetition is intended (English word order differs from P\u0101li).',
         '- "Origin": *split* = subnote made by split_deck.py; *clone* = subnote copied 1:1 from the Bhikkhun\u012b P\u0101timokkha deck.', '']
summary, detail = [], []
for parent in sorted(groups, key=lambda k: float(tn[k]['order']) if k in tn else 0):
    subs = [k for _, k in sorted(groups[parent])]
    p = tn.get(parent)
    if not p:
        continue
    origin = 'clone' if all(src(k) in sn for k in subs) else ('split' if not any(src(k) in sn for k in subs) else 'mixed')
    for fld in ('English', 'Alternative English'):
        W = words(p[fld]); J = sum((words(tn[k][fld]) for k in subs), [])
        if not W:
            continue
        if W == J:
            summary.append((parent, fld, 'OK', origin, len(subs))); continue
        sm = difflib.SequenceMatcher(None, W, J, autojunk=False)
        extra = [' '.join(J[j1:j2]) for op, i1, i2, j1, j2 in sm.get_opcodes() if op in ('insert', 'replace')]
        miss = [' '.join(W[i1:i2]) for op, i1, i2, j1, j2 in sm.get_opcodes() if op in ('delete', 'replace')]
        summary.append((parent, fld, 'REVIEW', origin, len(subs)))
        detail.append(f'\n---\n## {parent.replace("BI VIN PAT BI ", "")} \u2014 {fld}  ({len(subs)} subnotes, origin: {origin})\n')
        detail.append(f'**Whole rule:** {show(p[fld])}\n')
        for k in subs:
            detail.append(f'- **{k.replace("BI VIN PAT BI ", "")}:** {show(tn[k][fld]) or "*(empty)*"}')
        detail.append('')
        if extra:
            detail.append('**Repeated / extra in subnotes:** ' + ' \u00b7 '.join(f'\u201c{e}\u201d' for e in extra))
        if miss:
            detail.append('**In whole rule but missing from subnotes:** ' + ' \u00b7 '.join(f'\u201c{m}\u201d' for m in miss))

rev = [s for s in summary if s[2] == 'REVIEW']
lines.append(f'## Summary: {len(rev)} to review, {len(summary)-len(rev)} OK\n')
lines.append('| Rule | Field | Status | Origin | Subnotes |\n|---|---|---|---|---|')
for s in summary:
    lines.append(f'| {s[0].replace("BI VIN PAT BI ", "")} | {s[1]} | {"**REVIEW**" if s[2] == "REVIEW" else "OK"} | {s[3]} | {s[4]} |')
OUT.write_text('\n'.join(lines + detail) + '\n', encoding='utf-8')
print(len(rev), 'review;', len(summary) - len(rev), 'ok')
print([(s[0].replace('BI VIN PAT BI ', ''), s[1][:3], s[3]) for s in rev])
