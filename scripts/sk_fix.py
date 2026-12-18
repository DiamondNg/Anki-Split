# -*- coding: utf-8 -*-
"""Sekhiya fixes approved 2026-12-18.

 A. Alternative English of the grouped notes lists only the odd rule of each go/sit pair
    ("1. … lower robe {upper robe} …", "3. … go {sit} …"). Expand them like the pair notes:
    "1. … lower robe …<br><br>2. … upper robe …".  Bhikkhunī Pātimokkha deck SK 1-10, 11-20,
    21-26, SK; the For Bhikkhunī SK 0-10, 11-20, 21-30, SK get the same text afterwards via
    scripts/sync_bhikkhuni.py (direct sync + SK recompose).
 B. Story / Vibhaṅga / Non-offence (+ Pali) of grouped notes: each rule's block (blocks are
    separated by <hr>) gets its rule number: "1. …", "2. …".  Bhikkhunī Pātimokkha deck's 13
    SK range notes; For Bhikkhunī SK 11-20 (copy of SK 11-20) gets the identical value.
 C. For Bhikkhunī pair notes (SK 1 2 … SK 23 24) had story fields for their first rule only:
    add the second rule's block (same generator that produced all other For Bhikkhunī SK
    story fields), separated by <hr>, both numbered.

Usage: python sk_fix.py [--apply]
"""
import json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import story_update as su
import split_deck as sd
sd.DIR_PLI_BI = r'C:\bilara-data\root\pli\ms\vinaya\pli-tv-bi-vb'
sd.DIR_PLI_BU = r'C:\bilara-data\root\pli\ms\vinaya\pli-tv-bu-vb'
sd.DIR_ENG_BI = r'C:\bilara-data\translation\en\brahmali\vinaya\pli-tv-bi-vb'
sd.DIR_ENG_BU = r'C:\bilara-data\translation\en\brahmali\vinaya\pli-tv-bu-vb'
APPLY = '--apply' in sys.argv
F6 = ['Story', 'Vibha\u1e45ga', 'Non-offence', 'P.Story', 'P.Vibha\u1e45ga', 'P.Non-offence']
BR, HR = '<br><br>', '<br><br><hr><br><br>'
NUM = re.compile(r'^\d+\.\s')

def expand_alt_eng(text):
    out = []
    for seg in re.split(r'\s*<br><br>\s*', text.strip()):
        m = re.match(r'^(\d+)\.\s+(.*)$', seg, re.S)
        if m and re.search(r'lower robe \{upper robe\}|go \{sit\}', m.group(2)):
            n, body = int(m.group(1)), m.group(2)
            out.append(f'{n}. {sd._pair_alt_eng_first(body)}')
            out.append(f'{n + 1}. {sd._pair_alt_eng_second(body)}')
        else:
            out.append(seg)
    return BR.join(out)

def number_blocks(value, first):
    blocks = value.split(HR)
    return HR.join(b if NUM.match(b) else f'{first + i}. {b}' for i, b in enumerate(blocks)), len(blocks)

s, t = su.load(su.SRC), su.load(su.TGT)
changes = []   # (deck, noid, id, field, old, new)
problems = []
def stage(deck, notes, noid, f, new):
    if notes[noid][f] != new: changes.append((deck, noid, notes[noid]['id'], f, notes[noid][f], new))

# A
for k in ('BI VIN PAT SK 1-10', 'BI VIN PAT SK 11-20', 'BI VIN PAT SK 21-26', 'BI VIN PAT SK'):
    stage('source', s, k, 'Alternative English', expand_alt_eng(s[k]['Alternative English']))
# B
srcnew = {}
for k, n in s.items():
    m = re.fullmatch(r'BI VIN PAT SK (\d+)-(\d+)', k)
    if not m: continue
    a, b = int(m.group(1)), int(m.group(2))
    for f in F6:
        nv, cnt = number_blocks(n[f], a)
        if cnt != b - a + 1: problems.append((k, f, f'{cnt} blocks for {b - a + 1} rules')); continue
        srcnew[(k, f)] = nv
        stage('source', s, k, f, nv)
for f in F6:   # For Bhikkhunī clone SK 11-20
    if ('BI VIN PAT SK 11-20', f) in srcnew:
        stage('target', t, 'BI VIN PAT BI SK 11-20', f, srcnew[('BI VIN PAT SK 11-20', f)])
# C
for k, n in t.items():
    m = re.fullmatch(r'BI VIN PAT BI SK (\d+) (\d+)', k)
    if not m or not n['Story']: continue
    n1, n2 = int(m.group(1)), int(m.group(2))
    g1, g2 = sd.get_bilara_for_sk(n1), sd.get_bilara_for_sk(n2)
    for f in F6:
        if HR in n[f]: continue   # already done
        if n[f] != g1[f]: problems.append((k, f, 'rule-1 block differs from generator; skipped')); continue
        if not g2[f]: problems.append((k, f, f'no text for rule {n2}')); continue
        stage('target', t, k, f, f'{n1}. {n[f]}{HR}{n2}. {g2[f]}')

for c in changes:
    print(f'{c[0]:6} {c[1]:28} {c[3]:20} {len(c[4])}->{len(c[5])}')
print(len(changes), 'field changes; problems:', problems)
if APPLY:
    assert not problems
    json.dump([{'deck': c[0], 'noID': c[1], 'id': c[2], 'field': c[3], 'old': c[4]} for c in changes],
              open(os.path.join(su.ROOT, 'backups', 'sk_fix_before.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    by = {}
    for c in changes: by.setdefault(c[2], {})[c[3]] = c[5]
    for nid, fl in by.items(): su.inv('updateNoteFields', note={'id': nid, 'fields': fl})
    s2, t2 = su.load(su.SRC), su.load(su.TGT)
    bad = [c for c in changes if (s2 if c[0] == 'source' else t2)[c[1]][c[3]] != c[5]]
    print('applied; verify failures', len(bad))
