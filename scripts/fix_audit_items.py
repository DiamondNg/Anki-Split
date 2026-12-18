# -*- coding: utf-8 -*-
"""User-approved fixes from reviews/full_audit_2026-12-17.md (items 1-4).
  1. PC 155 / PC 147-156 / PC Alternative English: drop stray PDF page-break tail after [77].
  2. For Bhikkhunī SK 11-20: copy the 6 story fields from Bhikkhunī Pātimokkha SK 11-20.
  3. For Bhikkhunī SK 0-10 Alternative version: prepend the Sekhiya opening line.
  4. 'dosagāminiyo ,' -> 'dosagāminiyo,' in Pali / Alternative version.
Usage: python fix_audit_items.py [--apply]
"""
import json, os, sys, urllib.request, datetime
sys.stdout.reconfigure(encoding='utf-8')
APPLY = '--apply' in sys.argv
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = 'Pali Bhikkhun\u012b Patimokkha Memorizing'
TGT = 'Pali Bhikkhun\u012b Patimokkha Memorizing for Bhikkhun\u012b'
STORY = ['Story', 'Vibha\u1e45ga', 'Non-offence', 'P.Story', 'P.Vibha\u1e45ga', 'P.Non-offence']
TAIL = ' 73 Sikkham\u0101n\u0101ya, bhikkhave, bhikkhuniy\u0101 a\u00f1\u00f1\u0101tabba\u1e41 paripucchitabba\u1e41 paripa\u00f1hitabba\u1e41, aya\u1e41 tattha s\u0101m\u012bci.'
OPEN = 'Ime kho pan\u0101yy\u0101yo, sekhiy\u0101 dhamm\u0101 uddesa\u1e41 \u0101gacchanti.'

def inv(a, **p):
    r = json.loads(urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8766', json.dumps({'action': a, 'params': p, 'version': 6}).encode())).read())
    if r.get('error'): raise RuntimeError(r['error'])
    return r['result']

def load(deck):
    notes = inv('notesInfo', notes=inv('findNotes', query=f'"deck:{deck}"'))
    return {n['fields']['noID']['value']: {'id': n['noteId'], **{k: v['value'] for k, v in n['fields'].items()}} for n in notes}

s, t = load(SRC), load(TGT)
changes = []  # (deck, noid, id, field, old, new)
def stage(deck, notes, noid, field, new):
    old = notes[noid][field]
    if old != new: changes.append((deck, noid, notes[noid]['id'], field, old, new))

# 1
for deck, notes, pre in (('source', s, 'BI VIN PAT '), ('target', t, 'BI VIN PAT BI ')):
    for k in ('PC 155', 'PC 147-156', 'PC'):
        v = notes[pre + k]['Alternative English']
        if v.count(TAIL) == 0: continue   # already fixed
        assert v.count(TAIL) == 1, (pre + k, v.count(TAIL))
        stage(deck, notes, pre + k, 'Alternative English', v.replace(TAIL, ''))
# 2 — WITHDRAWN 2026-12-18: user decided For Bhikkhunī SK 11-20 should have NO story fields
#     (like the other For Bhikkhunī SK range notes); see clear_bi_sk11_20_story.py.
# 3
v = t['BI VIN PAT BI SK 0-10']['Alternative version']
if not v.startswith('Ime kho'):   # already fixed otherwise
    stage('target', t, 'BI VIN PAT BI SK 0-10', 'Alternative version', OPEN + '<br><br>' + v)
# 4
for deck, notes in (('source', s), ('target', t)):
    for k, n in notes.items():
        for f in ('Pali', 'Alternative version', 'English', 'Alternative English'):
            if 'dosag\u0101miniyo ,' in n[f]:
                stage(deck, notes, k, f, n[f].replace('dosag\u0101miniyo ,', 'dosag\u0101miniyo,'))

for c in changes:
    o, n = c[4], c[5]
    i = next((j for j in range(min(len(o), len(n))) if o[j] != n[j]), min(len(o), len(n)))
    print(f'{c[0]:6} {c[1]:30} {c[3]:20} len {len(o)}->{len(n)} | old …{o[max(0,i-40):i+60]!r}\n{"":59}| new …{n[max(0,i-40):i+60]!r}')
print(len(changes), 'field changes')
if APPLY:
    bk = os.path.join(HERE, '..', 'backups', 'audit_fixes_before.json')
    json.dump([{'deck': c[0], 'noID': c[1], 'id': c[2], 'field': c[3], 'old': c[4]} for c in changes], open(bk, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    by = {}
    for c in changes: by.setdefault(c[2], {})[c[3]] = c[5]
    for nid, flds in by.items(): inv('updateNoteFields', note={'id': nid, 'fields': flds})
    # verify
    s2, t2 = load(SRC), load(TGT)
    bad = [c for c in changes if (s2 if c[0] == 'source' else t2)[c[1]][c[3]] != c[5]]
    print('applied', len(changes), 'verify failures', len(bad))
