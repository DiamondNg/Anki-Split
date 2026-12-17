"""Compare the Bhikkhunī Pātimokkha deck's English field with SuttaCentral
Brahmali's pli-tv-bi-pm translation (local bilara-data).

Report only. Writes reviews/suttacentral_english_check.md.
Run:  python scripts/review_suttacentral_english.py
"""
import json, urllib.request, re, html, difflib, pathlib, unicodedata

ENDPOINT = 'http://127.0.0.1:8766'
SOURCE = 'Pali Bhikkhun\u012b Patimokkha Memorizing'
BILARA = r'C:\bilara-data\translation\en\brahmali\vinaya\pli-tv-bi-pm_translation-en-brahmali.json'
OUT = pathlib.Path(__file__).resolve().parent.parent / 'reviews' / 'suttacentral_english_check.md'


def call(action, **p):
    req = urllib.request.Request(ENDPOINT, data=json.dumps({'action': action, 'version': 6, 'params': p}).encode(), headers={'Content-Type': 'application/json'})
    r = json.loads(urllib.request.urlopen(req, timeout=120).read())
    return r['result']


def toks(s):
    s = html.unescape(re.sub(r'<[^>]+>', ' ', s)).replace('\xa0', ' ')
    s = s.replace('\u2019', "'").replace('\u2018', "'").replace('\u201c', '"').replace('\u201d', '"').replace('\u2014', ' \u2014 ')
    return re.findall(r"[A-Za-z\u00c0-\u024f\u1e00-\u1eff0-9']+(?:-[A-Za-z\u00c0-\u024f\u1e00-\u1eff0-9']+)*|[\u2014]", unicodedata.normalize('NFC', s))


sc = json.load(open(BILARA, encoding='utf-8'))
SW, SEG = [], []
for k, v in sc.items():
    for w in toks(v):
        SW.append(w); SEG.append(k)
low = [w.lower() for w in SW]

notes = call('notesInfo', notes=call('findNotes', query=f'"deck:{SOURCE}"'))
notes.sort(key=lambda n: float(n['fields']['order']['value'] or 0))

rows, detail = [], []
for n in notes:
    k = n['fields']['noID']['value']
    e = n['fields']['English']['value']
    if re.search(r'(\d+-\d+|^BI VIN PAT [A-Z\-]+$)', k):
        continue
    W = toks(e); Wl = [w.lower() for w in W]
    if len(W) < 3:
        continue
    L = len(W); best = (0, None)
    starts = [i for i in range(len(low) - 2) if low[i:i + 2] == Wl[:2]] or range(0, len(low), 1)
    for i in starts:
        win = low[i:i + L + 15]
        r = difflib.SequenceMatcher(None, Wl, win, autojunk=False)
        mb = r.get_matching_blocks(); end = max((b.b + b.size for b in mb if b.size), default=0)
        r2 = difflib.SequenceMatcher(None, Wl, low[i:i + end], autojunk=False).ratio()
        if r2 > best[0]:
            best = (r2, (i, i + end))
    ratio, (a, b) = best if best[1] else (0, (0, 0))
    if ratio == 1.0:
        rows.append((k, 'same', ratio)); continue
    segs = f'{SEG[a].split(":")[1]}\u2013{SEG[b-1].split(":")[1]}' if b > a else '?'
    sm = difflib.SequenceMatcher(None, Wl, low[a:b], autojunk=False)
    diffs = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'equal':
            continue
        d = ' '.join(W[i1:i2]) or '\u2205'; s = ' '.join(SW[a + j1:a + j2]) or '\u2205'
        ctx = ' '.join(W[max(0, i1 - 4):i1])
        diffs.append(f'  - \u2026{ctx} **[deck: {d}]** \u2192 **[SC: {s}]**')
    status = 'DIFF' if ratio > 0.6 else 'NO MATCH'
    rows.append((k, status, ratio))
    detail.append(f'\n### {k}  (similarity {ratio:.2f}, SC segments {segs})')
    detail += diffs[:25]

nd = [r for r in rows if r[1] != 'same']
rep = ['# SuttaCentral English check \u2014 Bhikkhun\u012b P\u0101timokkha deck', '',
       "Compares each note's **English** field with SuttaCentral `pli-tv-bi-pm` translation-en-brahmali (bilara-data `published` 654114e5, 2026-12-16). Report only.",
       'Composite notes (whole sections, vagga ranges) are skipped; their text repeats the rule notes. Differences in quote style, capitalisation, line breaks are ignored.', '',
       f'**{len(rows)} rule notes checked: {len(rows)-len(nd)} identical, {len([r for r in nd if r[1]=="DIFF"])} with differences, {len([r for r in nd if r[1]=="NO MATCH"])} not found on SuttaCentral.**', '',
       '| Note | Status | Similarity |', '|---|---|---|']
for r in nd:
    rep.append(f'| {r[0]} | {r[1]} | {r[2]:.2f} |')
rep.append('\n## Details')
OUT.write_text('\n'.join(rep + detail) + '\n', encoding='utf-8')
print(len(rows), 'checked;', len(nd), 'not identical:', [(r[0].replace('BI VIN PAT ', ''), r[1], round(r[2], 2)) for r in nd])
