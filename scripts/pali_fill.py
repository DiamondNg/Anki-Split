# -*- coding: utf-8 -*-
"""Add Pali lines that bilara-data has but the deck's Pali story fields skipped.

The old tool that filled the story fields dropped bilara segments whose English was blank
(the English for them sits in the next segment), so lines such as "Atha kho bhagavā—" or
"Manussā—" are missing from P.Story / P.Vibhaṅga / P.Non-offence.

Rule (conservative): a missing segment is inserted only when it lies between two deck
paragraphs that are adjacent in the deck AND match bilara segments exactly, the gap holds
at most 6 segments, and none of them is a heading. Nothing else in the field changes.
Restructured passages (e.g. SA 7, PJ 5 permutations) therefore stay as they are.

Usage: python pali_fill.py            -> preview reviews/pali_fill_preview.md
       python pali_fill.py --apply    -> backup + apply to both decks
"""
import json, os, re, sys, difflib
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import story_update as su

APPLY = '--apply' in sys.argv
ROOT = su.ROOT
PF = ['P.Story', 'P.Vibha\u1e45ga', 'P.Non-offence']
MAXGAP = int(next((a.split('=')[1] for a in sys.argv if a.startswith('--maxgap=')), 6))  # --maxgap=N

def is_heading(key):
    suf = key.split(':')[-1]
    return bool(re.search(r'(?:^|\.)0(?:\.\d+)?$', suf))

def fill(value, segs):
    pars = value.split('<br><br>')
    A = [su.norm(su.unwrap(su.PREF.sub('', p))[0]) for p in pars]   # ignore SK rule numbers
    pool = [(k, p) for k, e, p in segs if p]
    seg_index = {k: n for n, (k, e, p) in enumerate(segs)}
    B = [su.norm(su.PREF.sub('', p)) for k, p in pool]
    # map each deck paragraph to the bilara position of an exact match (in order)
    sm = difflib.SequenceMatcher(None, A, B, autojunk=False)
    pos = {}
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'equal':
            for x in range(i2 - i1): pos[i1 + x] = j1 + x
    out = []; added = []
    for i, p in enumerate(pars):
        out.append(p)
        if i in pos and i + 1 in pos:
            a, b = pos[i], pos[i + 1]
            gap = list(range(a + 1, b))
            # headings anywhere between the anchors (incl. ones with no Pali text) block the fill
            full = [segs[x][0] for x in range(seg_index[pool[a][0]] + 1, seg_index[pool[b][0]])]
            if 0 < len(gap) <= MAXGAP and not any(is_heading(k) for k in full):
                for g in gap:
                    txt = pool[g][1].strip().replace("<i lang='pi' translate='no'>", '<i lang="pi" translate="no">')
                    out.append(txt); added.append((pool[g][0], txt, su.unwrap(p)[0][:60]))
    return '<br><br>'.join(out), added

def main():
    s, t = su.load(su.SRC), su.load(su.TGT)
    plan = []
    for deck, notes in (('source', s), ('target', t)):
        for noid, n in sorted(notes.items(), key=lambda kv: int(kv[1]['order'])):
            if not any(n[f] for f in PF): continue
            segs, desc = su.pool_for(noid, n)
            if not segs: continue
            for f in PF:
                if not n[f]: continue
                nv, added = fill(n[f], segs)
                if added: plan.append((deck, noid, n['id'], f, n[f], nv, added, desc))
    src_plan = [p for p in plan if p[0] == 'source']
    tgt_clone = [p for p in plan if p[0] == 'target' and p[1].replace('BI VIN PAT BI ', 'BI VIN PAT ', 1) in s]
    tgt_own = [p for p in plan if p[0] == 'target' and p not in tgt_clone]
    # clones must receive exactly what their source note receives
    srcnew = {(p[1], p[3]): p[5] for p in src_plan}
    mism = [p[1] for p in tgt_clone if srcnew.get((p[1].replace('BI VIN PAT BI ', 'BI VIN PAT ', 1), p[3])) != p[5]]
    out = ['# Missing Pali story lines — ' + ('applied' if APPLY else 'preview'), '',
           f'Fields: {len(src_plan)} Bhikkhunī Pātimokkha deck + {len(tgt_clone)} For Bhikkhunī copies + {len(tgt_own)} For Bhikkhunī SK rule notes; '
           f'lines added: {sum(len(p[6]) for p in plan)}.', '']
    for deck, noid, nid, f, o, nv, added, desc in src_plan + tgt_own:
        out.append(f'### {"" if deck == "source" else "For Bhikkhunī "}`{noid}` — {f}  (ref {desc})')
        for k, txt, after in added: out.append(f'- after “{after}…” add: {txt}   `{k}`')
        out.append('')
    name = 'pali_fill_applied.md' if APPLY else 'pali_fill_preview.md'
    open(os.path.join(ROOT, 'reviews', name), 'w', encoding='utf-8').write('\n'.join(out))
    print(f'source fields {len(src_plan)}, target clone fields {len(tgt_clone)}, target own {len(tgt_own)}, lines {sum(len(p[6]) for p in plan)}, clone mismatches {mism}')
    if APPLY:
        assert not mism
        bk = os.path.join(ROOT, 'backups', 'pali_fill_before.json')
        json.dump([{'deck': p[0], 'noID': p[1], 'id': p[2], 'field': p[3], 'old': p[4]} for p in plan], open(bk, 'w', encoding='utf-8'), ensure_ascii=False)
        by = {}
        for p in plan: by.setdefault(p[2], {})[p[3]] = p[5]
        for nid, flds in by.items(): su.inv('updateNoteFields', note={'id': nid, 'fields': flds})
        s2, t2 = su.load(su.SRC), su.load(su.TGT)
        bad = [p for p in plan if (s2 if p[0] == 'source' else t2)[p[1]][p[3]] != p[5]]
        print('applied', len(plan), 'fields; verify failures', len(bad))

if __name__ == '__main__':
    main()
