# -*- coding: utf-8 -*-
"""Story-field fixes approved 2026-12-18 (both decks; For Bhikkhunī copies get identical values).

 1. Revert '… is finished.' lines changed by story_update.py back to the deck's wording
    (user: keep these closer to the Pali).
 2. Apply the remaining one-line English updates that story_update.py skipped
    (not '… is finished.' lines; PJ 5 and SA 7 are rebuilt instead).
 3. Sub-stories: paragraphs of the origin story (everything before 'Final ruling') that sit
    in Vibhaṅga / P.Vibhaṅga are moved into Story / P.Story (sub-story headings dropped,
    as Story fields carry no headings).
 4. PJ 5 and SA 7: all six story fields rebuilt from bilara-data in the deck's layout.
 5. NP 14 P.Vibhaṅga: add the 4 missing pāsāda / hammiya lines.

Usage: python story_fix2.py [--apply]   (preview -> reviews/story_fix2_preview.md)
"""
import json, os, re, sys, difflib
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import story_update as su

APPLY = '--apply' in sys.argv
ROOT = su.ROOT
F6 = ['Story', 'Vibha\u1e45ga', 'Non-offence', 'P.Story', 'P.Vibha\u1e45ga', 'P.Non-offence']
FIN = re.compile(r'is finished\.?[”’"]*$')
REBUILD = {'BI VIN PAT PJ 5', 'BI VIN PAT SA 7'}
BR = '<br><br>'

def is_head(key):
    return bool(re.search(r'(?:^|\.)0(?:\.\d+)?$', key.split(':')[-1]))

def classify(segs):
    """Yield (key, eng, pli, section, is_heading) following the deck's conventions."""
    sec = 'Story'
    out = []
    for k, e, p in segs:
        if is_head(k):
            lo = e.lower()
            if lo.startswith('homage') or p.lower().startswith('namo'):
                out.append((k, e, p, None, True)); continue
            if 'final ruling' in lo: sec = 'Ruling'
            elif 'ruling' in lo: sec = 'Story'
            elif re.search(r'non-offen', lo): sec = 'Non'
            elif re.search(r'(origin story|sub-?story|at verañjā|jataka|jātaka)', lo): sec = 'Story'
            else: sec = 'Vib'
            out.append((k, e, p, sec, True)); continue
        out.append((k, e, p, sec, False))
    return out

def rebuild(segs):
    res = {f: [] for f in F6}
    for k, e, p, sec, head in classify(segs):
        if sec in (None, 'Ruling'): continue
        if head:
            if sec == 'Vib' and e: res['Vibha\u1e45ga'].append(f'<b>{e.strip()}</b>')
            continue  # Story / Non-offence headings dropped; Pali headings dropped
        fe, fp = {'Story': ('Story', 'P.Story'), 'Vib': ('Vibha\u1e45ga', 'P.Vibha\u1e45ga'), 'Non': ('Non-offence', 'P.Non-offence')}[sec]
        if e: res[fe].append(e.strip())
        if p: res[fp].append(p.strip())
    fix = lambda x: x.replace("<i lang='pi' translate='no'>", '<i lang="pi" translate="no">')
    return {f: fix(BR.join(v)) for f, v in res.items()}

# ------------------------------------------------------------------ load
s, t = su.load(su.SRC), su.load(su.TGT)
orig = {('source', k): dict(v) for k, v in s.items()}
orig.update({('target', k): dict(v) for k, v in t.items()})
cur = {key: {f: v[f] for f in F6} for key, v in orig.items()}
log = []   # (step, deck, noid, field, detail)

def is_clone(noid):
    return noid.replace('BI VIN PAT BI ', 'BI VIN PAT ', 1) in s

# ------------------------------------------------------------------ 1. revert '… is finished.'
bk = json.load(open(os.path.join(ROOT, 'backups', 'story_english_before.json'), encoding='utf-8'))
for e in bk:
    key = (e['deck'], e['noID'])
    old = e['old'].split(BR); new = cur[key][e['field']].split(BR)
    if len(old) != len(new): continue
    ch = False
    for i, (a, b) in enumerate(zip(old, new)):
        if a != b and FIN.search(su.norm(a)):
            new[i] = a; ch = True; log.append((1, e['deck'], e['noID'], e['field'], f'{b}  →  {a}'))
    if ch: cur[key][e['field']] = BR.join(new)

# ------------------------------------------------------------------ 2-4 per note
for (deck, noid), flds in cur.items():
    if not any(flds[f] for f in F6): continue
    segs, desc = su.pool_for(noid, orig[(deck, noid)])
    if not segs: continue
    base = noid.replace('BI VIN PAT BI ', 'BI VIN PAT ', 1)
    # 4. rebuild PJ 5 / SA 7
    if base in REBUILD:
        new = rebuild(segs)
        for f in F6:
            if new[f] != flds[f]:
                log.append((4, deck, noid, f, f'{len(flds[f].split(BR))} → {len(new[f].split(BR))} paragraphs'))
                flds[f] = new[f]
        continue
    cls = classify(segs)
    # 3. sub-story paragraphs sitting in Vibhaṅga
    for fv, fs, li in (('Vibha\u1e45ga', 'Story', 1), ('P.Vibha\u1e45ga', 'P.Story', 2)):
        if not flds[fv]: continue
        story_txt = {}
        heads = set()
        for idx, c in enumerate(cls):
            txt = su.norm(c[li])
            if not txt: continue
            if c[3] == 'Story' and not c[4]: story_txt.setdefault(txt, idx)
            if c[4] and c[3] == 'Story': heads.add(txt)
        vp = flds[fv].split(BR)
        move, keep = [], []
        for p in vp:
            n = su.norm(su.unwrap(su.PREF.sub('', p))[0])
            if n in story_txt and n not in set(su.norm(x) for x in flds[fs].split(BR)):
                move.append((story_txt[n], p))
            elif n in heads:
                log.append((3, deck, noid, fv, f'heading dropped: {p}'))
            else:
                keep.append(p)
        if move:
            sp = flds[fs].split(BR)
            # insert each moved paragraph after the story paragraph with the nearest lower bilara index
            pos_of = {}
            for idx, c in enumerate(cls):
                tx = su.norm(c[li])
                if tx and c[3] == 'Story' and not c[4]: pos_of.setdefault(tx, idx)
            items = [(pos_of.get(su.norm(x), None), x) for x in sp]
            for bidx, p in move:
                at = len(items)
                for j in range(len(items) - 1, -1, -1):
                    if items[j][0] is not None and items[j][0] < bidx:
                        at = j + 1; break
                    if items[j][0] is not None and items[j][0] > bidx:
                        at = j
                items.insert(at, (bidx, p))
            flds[fs] = BR.join(x for _, x in items)
            flds[fv] = BR.join(keep)
            log.append((3, deck, noid, f'{fv} → {fs}', f'{len(move)} paragraphs moved, e.g. {move[0][1][:90]}'))
    # 2. one-line English updates skipped earlier (not '… is finished.')
    for f in ('Story', 'Vibha\u1e45ga', 'Non-offence'):
        if not flds[f]: continue
        bil = [c[1] for c in cls if c[1]]
        B = [su.norm(x) for x in bil]
        pars = flds[f].split(BR)
        A = [su.norm(su.unwrap(su.PREF.sub('', p))[0]) for p in pars]
        B = [su.norm(su.PREF.sub('', x)) for x in bil]
        sm = difflib.SequenceMatcher(None, A, B, autojunk=False)
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op != 'replace' or (i2 - i1) != (j2 - j1): continue   # strictly one-to-one blocks
            for x in range(i2 - i1):
                a, b = A[i1 + x], B[j1 + x]
                if FIN.search(a) or re.match(r'\(\d+\)', b): continue
                r = difflib.SequenceMatcher(None, a.split(), b.split(), autojunk=False).ratio()
                if r < 0.45: continue
                pref = (su.PREF.match(pars[i1 + x]).group(1) if su.PREF.match(pars[i1 + x]) else '')
                inner, wrapped = su.unwrap(pars[i1 + x][len(pref):])
                if re.search(r'<(?!/?i[ >])', inner): continue
                nb = bil[j1 + x].strip().replace("<i lang='pi' translate='no'>", '<i lang="pi" translate="no">')
                nb = su.PREF.sub('', nb)
                pars[i1 + x] = pref + (f'<b>{nb}</b>' if wrapped else nb)
                log.append((2, deck, noid, f, f'{inner}  →  {nb}'))
        flds[f] = BR.join(pars)

# ------------------------------------------------------------------ 5. NP 14
NP14 = ['Ekakulassa pāsādo hoti, antopāsāde cīvaraṁ nikkhipitvā antopāsāde vatthabbaṁ.',
        'Nānākulassa pāsādo hoti, nānāgabbhā nānāovarakā. Yasmiṁ gabbhe cīvaraṁ nikkhittaṁ hoti tasmiṁ gabbhe vatthabbaṁ dvāramūle vā, hatthapāsā vā na vijahitabbaṁ.',
        'Ekakulassa hammiyaṁ hoti, antohammiye cīvaraṁ nikkhipitvā antohammiye vatthabbaṁ.',
        'Nānākulassa hammiyaṁ hoti, nānāgabbhā nānāovarakā. Yasmiṁ gabbhe cīvaraṁ nikkhittaṁ hoti tasmiṁ gabbhe vatthabbaṁ dvāramūle vā, hatthapāsā vā na vijahitabbaṁ.']
segs, _ = su.pool_for('BI VIN PAT NP 14', s['BI VIN PAT NP 14'])
bilmap = {k.split(':')[-1]: p.strip() for k, e, p in segs}
NP14 = [bilmap[x] for x in ('3.8.1', '3.8.2', '3.9.1', '3.9.2')]   # exact bilara text
for deck, noid in (('source', 'BI VIN PAT NP 14'), ('target', 'BI VIN PAT BI NP 14')):
    pars = cur[(deck, noid)]['P.Vibha\u1e45ga'].split(BR)
    if NP14[0] in pars: continue   # already added
    i = next(n for n, p in enumerate(pars) if p.startswith('Nānākulassa māḷo hoti'))
    assert pars[i + 1].startswith('Ekakulassa nāvā hoti')
    pars[i + 1:i + 1] = NP14
    cur[(deck, noid)]['P.Vibha\u1e45ga'] = BR.join(pars)
    log.append((5, deck, noid, 'P.Vibha\u1e45ga', '4 lines added after "Nānākulassa māḷo hoti…"'))

# ------------------------------------------------------------------ checks + output
changes = [(k, f, orig[k][f], cur[k][f]) for k in cur for f in F6 if cur[k][f] != orig[k][f]]
mism = []
for (deck, noid), f, o, n in changes:
    if deck == 'target' and is_clone(noid):
        sv = cur[('source', noid.replace('BI VIN PAT BI ', 'BI VIN PAT ', 1))][f]
        if sv != n: mism.append((noid, f))
out = ['# Story fixes (2026-12-18) — ' + ('applied' if APPLY else 'preview'), '',
       f'Changed fields: {len(changes)} (both decks). Clone mismatches: {len(mism)}.', '']
names = {1: '1. "… is finished." lines reverted to deck wording', 2: '2. One-line English updates',
         3: '3. Sub-story paragraphs moved from Vibhaṅga to Story', 4: '4. PJ 5 / SA 7 rebuilt from bilara-data', 5: '5. NP 14 missing Pali lines'}
for step in range(1, 6):
    rows = [l for l in log if l[0] == step and (l[1] == 'source' or not is_clone(l[2]))]
    out += [f'## {names[step]} ({len(rows)})', '']
    for _, deck, noid, f, det in rows:
        out.append(f'- {"" if deck == "source" else "For Bhikkhunī "}`{noid}` {f}: {det}')
    out.append('')
open(os.path.join(ROOT, 'reviews', 'story_fix2_' + ('applied' if APPLY else 'preview') + '.md'), 'w', encoding='utf-8').write('\n'.join(out))
for step in range(1, 6):
    print(names[step], sum(1 for l in log if l[0] == step))
print('changed fields', len(changes), 'clone mismatches', mism[:10])
if APPLY:
    assert not mism
    json.dump([{'deck': k[0], 'noID': k[1], 'id': orig[k]['id'], 'field': f, 'old': o} for k, f, o, n in changes],
              open(os.path.join(ROOT, 'backups', 'story_fix2_before.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    by = {}
    for k, f, o, n in changes: by.setdefault(orig[k]['id'], {})[f] = n
    for nid, fl in by.items(): su.inv('updateNoteFields', note={'id': nid, 'fields': fl})
    s2, t2 = su.load(su.SRC), su.load(su.TGT)
    bad = [(k, f) for k, f, o, n in changes if (s2 if k[0] == 'source' else t2)[k[1]][f] != n]
    print('applied; verify failures', len(bad))
