# -*- coding: utf-8 -*-
"""Bring the story fields of both decks up to date with local bilara-data (C:\\bilara-data).

Method (keeps the deck's own layout untouched):
  * each field is split into paragraphs on <br><br>;
  * paragraphs are aligned, in order, with the segments of the reference bilara file
    (bhikkhunī Vibhaṅga file if it has text, otherwise the Bhikkhu rule named in
    `Bhikkhu_rule_match`; Sekhiya ranges use each rule's file in turn);
  * a paragraph that is not identical to its aligned segment but clearly the same sentence
    (similarity >= 0.6) gets the segment's current wording. <b>..</b> wrappers are kept.
  * paragraphs with no counterpart are left alone; missing bilara segments are not added.

English fields (Story, Vibhaṅga, Non-offence) are updated with --apply.
Pali fields (P.*) are only reported.

Usage: python story_update.py            -> preview reviews/story_update_preview.md
       python story_update.py --apply    -> backup + update English fields in both decks
"""
import json, os, re, sys, glob, html, difflib, unicodedata, urllib.request
sys.stdout.reconfigure(encoding='utf-8')
APPLY = '--apply' in sys.argv
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
BILARA = r'C:\bilara-data'
SRC = 'Pali Bhikkhun\u012b Patimokkha Memorizing'
TGT = 'Pali Bhikkhun\u012b Patimokkha Memorizing for Bhikkhun\u012b'
ENG_F = ['Story', 'Vibha\u1e45ga', 'Non-offence']
PLI_F = ['P.Story', 'P.Vibha\u1e45ga', 'P.Non-offence']
CODE = {'PJ': 'pj', 'SA': 'ss', 'NP': 'np', 'PC': 'pc', 'PD': 'pd', 'SK': 'sk'}
LONG = {'p\u0101r\u0101j': 'pj', 'sa\u1e45gh': 'ss', 'nissa': 'np', 'p\u0101cit': 'pc', 'p\u0101\u1e6did': 'pd', 'sekhi': 'sk'}

def inv(a, **p):
    r = json.loads(urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8766', json.dumps({'action': a, 'params': p, 'version': 6}).encode())).read())
    if r.get('error'): raise RuntimeError(r['error'])
    return r['result']

def load(deck):
    notes = inv('notesInfo', notes=inv('findNotes', query=f'"deck:{deck}"'))
    return {n['fields']['noID']['value']: {'id': n['noteId'], **{k: v['value'] for k, v in n['fields'].items()}} for n in notes}

# ---------------------------------------------------------------- bilara
_cache = {}
def bilara_file(which, code, n):
    key = (which, code, n)
    if key in _cache: return _cache[key]
    res = None
    for lang, sub in (('pli', os.path.join('root', 'pli', 'ms')), ('eng', os.path.join('translation', 'en', 'brahmali'))):
        d = os.path.join(BILARA, sub, 'vinaya', f'pli-tv-{which}-vb', f'pli-tv-{which}-vb-{code}')
        hit = None
        for p in glob.glob(os.path.join(d, '*.json')):
            m = re.search(rf'pli-tv-{which}-vb-{code}(\d+)(?:-(\d+))?_', os.path.basename(p))
            if m and int(m.group(1)) <= n <= int(m.group(2) or m.group(1)):
                hit = p; break
        if not hit: _cache[key] = None; return None
        res = res or {}
        res[lang] = json.load(open(hit, encoding='utf-8'))
        res[lang + '_name'] = os.path.basename(hit).split('_')[0]
    _cache[key] = res
    return res

def segments(f):
    pli, eng = f['pli'], f['eng']
    keys = list(pli) + [k for k in eng if k not in pli]
    out = []
    for k in keys:
        if k.split(':')[-1].startswith('0.'): continue
        e = (eng.get(k) or '').strip(); p = (pli.get(k) or '').strip()
        if e or p: out.append((k, e, p))
    return out

def has_text(f):
    return f is not None and sum(1 for s in segments(f) if s[1]) > 15

def bu_target(t):
    m = re.search(r'Matches Bu ([A-Z]+) (\d+)(?:-(\d+))?', t or '')
    if m: return CODE.get(m.group(1)), int(m.group(2)), int(m.group(3) or m.group(2))
    m = re.search(r'Bhikkhu (\S+) (\d+)', t or '')
    if m:
        nm = unicodedata.normalize('NFC', m.group(1)).lower()
        for k, c in LONG.items():
            if nm.startswith(k): return c, int(m.group(2)), int(m.group(2))
    return None

def pool_for(noid, note):
    """Return (list of segments, description)."""
    m = re.fullmatch(r'BI VIN PAT (?:BI )?(PJ|SA|NP|PC|PD|SK) (\d+)(?:(?:-| )(\d+))?', noid)
    if not m: return None, 'not a rule note'
    sec, a = m.group(1), int(m.group(2)); b = int(m.group(3) or a)
    code = CODE[sec]
    segs, used = [], []
    if sec == 'SK':
        for n in range(a, b + 1):
            f = bilara_file('bi', 'sk', n)
            if not has_text(f): f = bilara_file('bu', 'sk', n)
            if f and f['eng_name'] not in used:
                segs += segments(f); used.append(f['eng_name'])
        return segs, ', '.join(used)
    f = bilara_file('bi', code, a)
    if has_text(f):
        return segments(f), f['eng_name']
    bt = bu_target(note.get('Bhikkhu_rule_match', ''))
    if not bt: return None, 'no bhikkhunī file and no Bhikkhu match'
    for n in range(bt[1], bt[2] + 1):
        f = bilara_file('bu', bt[0], n)
        if f and f['eng_name'] not in used:
            segs += segments(f); used.append(f['eng_name'])
    return (segs or None), ', '.join(used) or 'Bhikkhu file not found'

# ---------------------------------------------------------------- alignment
WRAP = re.compile(r'^<b>(.*)</b>$', re.S)
def unwrap(p):
    m = WRAP.match(p)
    return (m.group(1), True) if m else (p, False)
def norm(x):
    x = re.sub(r'<[^>]+>', ' ', x.replace('&nbsp;', ' '))
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFC', html.unescape(x))).strip()

SKIPPED = []
PREF = re.compile(r'^(\d+\.\s+)')
def update_field(value, bil):
    """Return (new_value, [(old_par, new_par)], n_unmatched)."""
    pars = value.split('<br><br>')
    # Sekhiya grouped notes number each rule's block ("1. …"); compare without it, keep it
    prefs = [(PREF.match(p).group(1) if PREF.match(p) else '') for p in pars]
    pars = [p[len(x):] for p, x in zip(pars, prefs)]
    bil = [PREF.sub('', x) for x in bil]
    A = [norm(unwrap(p)[0]) for p in pars]
    B = [norm(x) for x in bil]
    sm = difflib.SequenceMatcher(None, A, B, autojunk=False)
    new = list(pars); changes = []; unmatched = 0
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'equal': continue
        j = j1
        for i in range(i1, i2):
            best, bj = 0, None
            for jj in range(j, j2):
                r = difflib.SequenceMatcher(None, A[i], B[jj], autojunk=False).ratio()
                if r > best: best, bj = r, jj
                if r == 1: break
            if bj is not None:
                la, lb = len(A[i]), len(B[bj])
                lr = lb / la if la else 9
                ok = (best >= 0.75 and 0.7 <= lr <= 1.4) or (best >= 0.6 and max(la, lb) <= 60)
            else:
                ok = False
            if ok and re.search(r'is finished\.?[”’"]*$', A[i]):
                ok = False   # user 2026-12-18: keep the deck's '… is finished.' wording (closer to the Pali)
            if ok and A[i] != B[bj]:
                # resegmentation guard: words dropped from the deck paragraph that now sit in a
                # neighbouring bilara segment mean SuttaCentral re-split the text -> leave it
                if re.match(r'\(\d+\)', B[bj]) and not re.match(r'\(\d+\)', A[i]):
                    ok = False   # SuttaCentral renumbered/split this permutation (e.g. PJ 5)
                ta, tb = A[i].split(), B[bj].split()
                wsm = difflib.SequenceMatcher(None, ta, tb, autojunk=False)
                neigh = ' ' + ' '.join(B[max(0, bj - 2):bj] + B[bj + 1:bj + 3]) + ' '
                for op, a1, a2, b1, b2 in wsm.get_opcodes():
                    if op in ('delete', 'replace') and a2 - a1 >= 3:
                        span = ta[a1:a2]
                        if any(' ' + ' '.join(span[w:w + 3]) + ' ' in neigh for w in range(len(span) - 2)):
                            ok = False; break
            if ok:
                inner, wrapped = unwrap(pars[i])
                if re.search(r'<(?!/?b>|/?i[ >])', inner) or ('<b>' in inner):
                    unmatched += 1; j = bj + 1; continue  # paragraph with other markup: leave
                if A[i] != B[bj]:
                    np_ = bil[bj].strip().replace("<i lang='pi' translate='no'>", '<i lang="pi" translate="no">')
                    np_ = f'<b>{np_}</b>' if wrapped else np_
                    new[i] = np_; changes.append((pars[i], np_))
                j = bj + 1
            else:
                unmatched += 1
                if bj is not None and best >= 0.5 and A[i] != B[bj]:
                    SKIPPED.append((pars[i], bil[bj]))
    return '<br><br>'.join(x + p for x, p in zip(prefs, new)), changes, unmatched

# ---------------------------------------------------------------- main
def main():
    global s, t
    s, t = load(SRC), load(TGT)
    plan = []   # (deck, noid, id, field, old, new, changes)
    report = []
    skipped_rep = []
    notes_done = 0
    for deck, notes in (('source', s), ('target', t)):
        for noid, n in sorted(notes.items(), key=lambda kv: int(kv[1]['order'])):
            if not any(n[f] for f in ENG_F + PLI_F): continue
            segs, desc = pool_for(noid, n)
            if not segs:
                report.append(f'- {deck} `{noid}`: SKIPPED ({desc})'); continue
            notes_done += 1
            for f in ENG_F + PLI_F:
                if not n[f]: continue
                bil = [sg[1] if f in ENG_F else sg[2] for sg in segs]
                bil = [x for x in bil if x]
                k0 = len(SKIPPED)
                nv, ch, um = update_field(n[f], bil)
                if f in ENG_F and len(SKIPPED) > k0 and not (deck == 'target' and noid.replace('BI VIN PAT BI ', 'BI VIN PAT ', 1) in s):
                    skipped_rep.append((deck, noid, f, SKIPPED[k0:]))
                if ch:
                    plan.append((deck, noid, n['id'], f, n[f], nv, ch, desc))

    eng_plan = [p for p in plan if p[3] in ENG_F]
    pli_plan = [p for p in plan if p[3] in PLI_F]
    out = ['# Story fields vs bilara-data — preview', '',
           f'Notes with story fields compared: {notes_done}. English field updates: {len(eng_plan)} fields '
           f'({sum(len(p[6]) for p in eng_plan)} paragraphs). Pali differences (report only): {len(pli_plan)} fields '
           f'({sum(len(p[6]) for p in pli_plan)} paragraphs).', ''] + report + ['']
    for title, pl in (('English (to be updated)', eng_plan), ('Pali (report only)', pli_plan)):
        out += [f'## {title}', '']
        for deck, noid, nid, f, o, nv, ch, desc in pl:
            if deck == 'target' and title.startswith('English'):
                # clones mirror the source; list only non-clone target notes in full
                src_id = noid.replace('BI VIN PAT BI ', 'BI VIN PAT ', 1)
                if src_id in s: continue
            out.append(f'### {deck} `{noid}` — {f}  (ref {desc})')
            for a, b in ch:
                out.append(f'- old: {a}\n  - new: {b}')
            out.append('')
    out += ['## English paragraphs NOT updated (SuttaCentral restructured or merged them; left as they are)', '']
    for deck, noid, f, sk in skipped_rep:
        out.append(f'### {deck} `{noid}` — {f}')
        for a, b in sk: out.append(f'- deck: {a}\n  - bilara: {b}')
        out.append('')
    open(os.path.join(ROOT, 'reviews', 'story_update_preview.md'), 'w', encoding='utf-8').write('\n'.join(out))
    print('English paragraphs left unchanged (restructured):', sum(len(x[3]) for x in skipped_rep))
    print(f'notes compared {notes_done}; English fields to update {len(eng_plan)} ({sum(len(p[6]) for p in eng_plan)} paragraphs); Pali fields differing {len(pli_plan)} ({sum(len(p[6]) for p in pli_plan)} paragraphs)')
    print('\n'.join(report))

    if APPLY:
        bk = os.path.join(ROOT, 'backups', 'story_english_before.json')
        json.dump([{'deck': p[0], 'noID': p[1], 'id': p[2], 'field': p[3], 'old': p[4]} for p in eng_plan], open(bk, 'w', encoding='utf-8'), ensure_ascii=False)
        by = {}
        for p in eng_plan: by.setdefault(p[2], {})[p[3]] = p[5]
        for nid, flds in by.items(): inv('updateNoteFields', note={'id': nid, 'fields': flds})
        s2, t2 = load(SRC), load(TGT)
        bad = [p for p in eng_plan if (s2 if p[0] == 'source' else t2)[p[1]][p[3]] != p[5]]
        print('applied', len(eng_plan), 'fields; verify failures', len(bad))


if __name__ == '__main__':
    main()
