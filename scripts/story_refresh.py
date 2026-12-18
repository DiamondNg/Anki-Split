# -*- coding: utf-8 -*-
"""Regenerate the 6 story fields of the Bhikkhunī Pātimokkha deck from bilara-data.

Reference per note:
  * bhikkhunī Vibhaṅga file  pli-tv-bi-vb-<code><n>   if it exists, else
  * the Bhikkhu rule named in `Bhikkhu_rule_match` ("Matches Bu PC 37",
    "Bhikkhu Pācittiya 39", ...) -> pli-tv-bu-vb-<code><n>.

Output format reproduces the deck's existing layout:
  Story / P.Story          origin story segments (headers and final ruling dropped)
  Vibhaṅga / P.Vibhaṅga    sub-section headers in <b>..</b> (Definitions, Permutations ...)
  Non-offence / P.Non-off. non-offence segments
  segments joined with <br><br>.

Usage:  python story_refresh.py compare   -> writes reviews/story_refresh_compare.md
"""
import json, os, re, sys, glob, html, difflib, unicodedata
sys.stdout.reconfigure(encoding='utf-8')

BILARA = r'C:\bilara-data'
FIELDS = ['Story', 'Vibha\u1e45ga', 'Non-offence', 'P.Story', 'P.Vibha\u1e45ga', 'P.Non-offence']
CODE = {'PJ': 'pj', 'SA': 'ss', 'SS': 'ss', 'NP': 'np', 'PC': 'pc', 'PD': 'pd', 'SK': 'sk'}
LONG = {'p\u0101r\u0101jika': 'pj', 'sa\u1e45gh\u0101disesa': 'ss', 'nissaggiya': 'np',
        'p\u0101cittiya': 'pc', 'p\u0101\u1e6dides\u0101n\u012bya': 'pd', 'sekhiya': 'sk'}

def _files(which, code):
    pli = glob.glob(os.path.join(BILARA, 'root', 'pli', 'ms', 'vinaya', f'pli-tv-{which}-vb', f'pli-tv-{which}-vb-{code}', '*.json'))
    eng = glob.glob(os.path.join(BILARA, 'translation', 'en', 'brahmali', 'vinaya', f'pli-tv-{which}-vb', f'pli-tv-{which}-vb-{code}', '*.json'))
    return pli, eng

def _pick(paths, which, code, a, b=None):
    """file covering rules a..b: exact single file or bundled range file."""
    b = b or a
    for p in paths:
        m = re.search(rf'pli-tv-{which}-vb-{code}(\d+)(?:-(\d+))?_', os.path.basename(p))
        if not m: continue
        lo, hi = int(m.group(1)), int(m.group(2) or m.group(1))
        if lo <= a and b <= hi:
            return p, (lo, hi)
    return None, None

def load_ref(which, code, a, b=None):
    pli_paths, eng_paths = _files(which, code)
    pp, rp = _pick(pli_paths, which, code, a, b)
    ep, re_ = _pick(eng_paths, which, code, a, b)
    if not pp or not ep: return None
    pli = json.load(open(pp, encoding='utf-8')); eng = json.load(open(ep, encoding='utf-8'))
    return pli, eng, os.path.basename(ep).split('_')[0], rp

def sort_keys(keys):
    def k(x):
        return [int(t) if t.isdigit() else t for t in re.split(r'(\d+)', x.split(':')[-1])]
    return sorted(keys, key=k)

STORY_HDR = re.compile(r'(origin story|sub-story|at verañjā|story)', re.I)
NONOFF_HDR = re.compile(r'(non-offen[cs]e|anāpatti)', re.I)

def extract(pli, eng, rule_prefix=None):
    """rule_prefix: e.g. 'pli-tv-bu-vb-sk1:' style filtering not used; bundles handled by caller."""
    out = {f: [] for f in FIELDS}
    sec = 'Story'
    # bilara JSON files are stored in document order; keep it (bundles mix rule prefixes)
    keys = list(pli) + [k for k in eng if k not in pli]
    for key in keys:
        suf = key.split(':')[-1]
        if suf.startswith('0.'): continue
        e = (eng.get(key) or '').strip(); p = (pli.get(key) or '').strip()
        if not e and not p: continue
        if re.search(r'(?:^|\.)0(?:\.\d+)?$', suf):
            lo = e.lower()
            if 'final ruling' in lo:
                sec = 'Ruling'
            elif 'ruling' in lo:
                sec = 'Story'   # preliminary rulings stay inside the story, header dropped
            elif NONOFF_HDR.search(lo):
                sec = 'Non'
            elif STORY_HDR.search(lo) and 'case' not in lo:
                sec = 'Story'
            else:
                sec = 'Vib'
                if e: out['Vibha\u1e45ga'].append(f'<b>{e}</b>')
                if p: out['P.Vibha\u1e45ga'].append(f'<b>{p}</b>')
            continue
        if sec == 'Ruling':
            continue
        if sec == 'Story':
            if e: out['Story'].append(e)
            if p: out['P.Story'].append(p)
        elif sec == 'Vib':
            if e: out['Vibha\u1e45ga'].append(e)
            if p: out['P.Vibha\u1e45ga'].append(p)
        elif sec == 'Non':
            if e: out['Non-offence'].append(e)
            if p: out['P.Non-offence'].append(p)
    return {f: '<br><br>'.join(v) for f, v in out.items()}

def bu_target(match_text):
    t = match_text or ''
    m = re.search(r'Matches Bu ([A-Z]+) (\d+)(?:-(\d+))?', t)
    if m:
        return CODE.get(m.group(1)), int(m.group(2)), int(m.group(3)) if m.group(3) else None
    m = re.search(r'Bhikkhu (\S+?) (\d+)', t)
    if m:
        name = unicodedata.normalize('NFC', m.group(1)).lower()
        for k, c in LONG.items():
            if name.startswith(k[:5]): return c, int(m.group(2)), None
    return None

def reference_for(noid, note):
    m = re.fullmatch(r'BI VIN PAT (PJ|SA|NP|PC|PD|SK) (\d+)(?:-(\d+))?', noid)
    if not m: return None
    sec, a, b = m.group(1), int(m.group(2)), int(m.group(3)) if m.group(3) else None
    code = CODE[sec]
    r = load_ref('bi', code, a, b)
    src = 'bi'
    if r:
        # bhikkhunī PJ 1-4 files hold only a cross-reference comment
        test = extract(r[0], r[1])
        if not test['Vibha\u1e45ga'] and not test['Non-offence']:
            r = None
    if not r:
        bt = bu_target(note.get('Bhikkhu_rule_match', ''))
        if not bt: return None
        bcode, ba, bb = bt
        r = load_ref('bu', bcode, ba, bb)
        src = 'bu'
        if not r: return None
        a, b = ba, bb
        code = bcode
    pli, eng, fname, (lo, hi) = r
    if (lo, hi) != (a, b or a) and lo != hi:
        # bundled file: keep only keys of the wanted rule(s) when keys carry the rule number
        pass
    return src, fname, extract(pli, eng)

def norm(s):
    s = re.sub(r'<[^>]+>', ' ', s.replace('&nbsp;', ' '))
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFC', html.unescape(s))).strip()

if __name__ == '__main__':
    d = json.load(open(r'C:\Users\ngxin\AppData\Local\Temp\opencode\decks_compact.json', encoding='utf-8'))
    src = d['source']
    rows = []; stats = {}
    for noid, v in sorted(src.items(), key=lambda kv: int(kv[1]['order'])):
        if not any(v.get(f) for f in FIELDS): continue
        ref = reference_for(noid, v)
        if not ref:
            rows.append((noid, 'NO REFERENCE', '', {})); continue
        which, fname, exp = ref
        res = {}
        for f in FIELDS:
            dv, ev = v.get(f, ''), exp.get(f, '')
            if dv == ev: st = 'EXACT'
            elif norm(dv) == norm(ev): st = 'SPACING'
            else:
                a, b = norm(dv).split(), norm(ev).split()
                sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
                ops = [(op, ' '.join(a[i1:i2]), ' '.join(b[j1:j2])) for op, i1, i2, j1, j2 in sm.get_opcodes() if op != 'equal']
                st = ('DIFF', round(sm.ratio(), 3), ops)
            res[f] = st
            key = st if isinstance(st, str) else 'DIFF'
            stats.setdefault(f, {}).setdefault(key, 0); stats[f][key] += 1
        rows.append((noid, which, fname, res))
    json.dump([(r[0], r[1], r[2], {f: (s if isinstance(s, str) else list(s)) for f, s in r[3].items()}) for r in rows],
              open(os.path.join(os.path.dirname(__file__), '..', 'reviews', 'story_refresh_compare.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    for f, c in stats.items(): print(f, c)
    print('no reference:', [r[0] for r in rows if r[1] == 'NO REFERENCE'])
