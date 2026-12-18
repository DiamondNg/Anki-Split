# -*- coding: utf-8 -*-
"""Bhikkhu Pātimokkha deck (Pali Patimokkha Memorizing Simple): add the 6 story fields from bilara-data.

What it does
  1. Creates note type  'Pali Sentences Bhikkhu Pātimokkha'  = the 9 fields of 'Pali Sentences'
     + Story, Vibhaṅga, Non-offence, P.Story, P.Vibhaṅga, P.Non-offence, with the Bhikkhunī-style
     card templates from templates/bhikkhu/ (no edition toggle).  'Pali Sentences' itself is untouched
     (it is shared with SBS chanting book etc.).
  2. Generates the story fields from C:\\bilara-data (pli-tv-bu-vb-*, Brahmali English + Pali root),
     in the Bhikkhunī deck layout:
       Story / P.Story           origin story (+ Jātaka), headers and final ruling dropped
       Vibhaṅga / P.Vibhaṅga     sub-section headers in <b>..</b> (Definitions, Permutations, ...)
       Non-offence / P.Non-off.  non-offence clauses + the rule's own "… is finished." line
       segments joined with <br><br>; tag attributes use double quotes.
     Chapter titles before the story and chapter-end summaries after "… is finished." are left out.
     Sekhiya: the final ruling and the lines after it go to Vibhaṅga (For Bhikkhunī SK layout).
     Only whole-rule notes get stories: VIN PAT PA n / SA n / AN n / NP n / PC n / PD n / SK n;
     SK pair notes (VIN PAT SK 1 2) get both rules, "1. …" <hr> "2. …".
     Sentence sub-notes (PA 1.1), composites (PA, NP V1, PC, SK V1 …) and AS get none
     (bilara pli-tv-bu-vb-as1-7 has only the rule text).
  3. Moves the deck's notes to the new note type (fields copied by name, same card ords, tags kept).

Usage:  python bu_story_import.py            dry run -> reviews/bu_story_import_preview.md
        python bu_story_import.py --apply    write to Anki (run scripts/bu_backup.py first)
        python bu_story_import.py --test     only test the note-type switch on a throw-away note
"""
import json, os, re, sys, glob, urllib.request, time
sys.stdout.reconfigure(encoding='utf-8')

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BILARA = r'C:\bilara-data'
DECK = 'Pali Patimokkha Memorizing Simple'
OLD_MODEL = 'Pali Sentences'
NEW_MODEL = 'Pali Sentences Bhikkhu P\u0101timokkha'
F6 = ['Story', 'Vibha\u1e45ga', 'Non-offence', 'P.Story', 'P.Vibha\u1e45ga', 'P.Non-offence']
BR, HR = '<br><br>', '<br><br><hr><br><br>'
CODE = {'PA': 'pj', 'SA': 'ss', 'AN': 'ay', 'NP': 'np', 'PC': 'pc', 'PD': 'pd', 'SK': 'sk'}
APPLY = '--apply' in sys.argv
TEST = '--test' in sys.argv

def inv(action, **params):
    r = urllib.request.Request('http://127.0.0.1:8766',
        data=json.dumps({'action': action, 'version': 6, 'params': params}).encode(),
        headers={'Content-Type': 'application/json'})
    res = json.load(urllib.request.urlopen(r))
    if res.get('error'): raise RuntimeError(f'{action}: {res["error"]}')
    return res['result']

# --------------------------------------------------------------------------- bilara
def files(code, n):
    sub = f'pli-tv-bu-vb-{code}'
    p = glob.glob(os.path.join(BILARA, 'root', 'pli', 'ms', 'vinaya', 'pli-tv-bu-vb', sub, f'{sub}{n}_*.json'))
    e = glob.glob(os.path.join(BILARA, 'translation', 'en', 'brahmali', 'vinaya', 'pli-tv-bu-vb', sub, f'{sub}{n}_*.json'))
    if len(p) != 1 or len(e) != 1: return None
    return json.load(open(p[0], encoding='utf-8')), json.load(open(e[0], encoding='utf-8'))

STORY_HDR = re.compile(r'(origin story|sub-story|at verañjā|story)', re.I)
NONOFF_HDR = re.compile(r'(non-offen[cs]e|anāpatti)', re.I)
JATAKA_HDR = re.compile(r'j[āa]taka', re.I)
# the rule's own closing line ("The training rule on lying, the first, is finished.",
# "The first offense entailing expulsion is finished.", "The first undetermined offense … is finished.");
# not the mid-text "The section for recitation on … is finished." lines
FINISHED = re.compile(r'(training rule|offense entailing expulsion|undetermined offense)\b.*\bis finished\.\s*$', re.I)

def dq(s):
    """attribute quotes inside tags -> double quotes (Bhikkhunī deck convention)"""
    return re.sub(r'<[^>]+>', lambda m: re.sub(r"(\s[\w-]+)='([^']*)'", r'\1="\2"', m.group(0)), s)

def extract(code, n):
    d = files(code, n)
    if not d: return None, {'error': f'no bilara file for {code}{n}'}
    pli, eng = d
    out = {f: [] for f in F6}
    info = {'dropped_after_finish': 0, 'dropped_leading_headers': [], 'finished_line': None}
    sec, started, done = 'Story', False, False
    keys = list(pli) + [k for k in eng if k not in pli]
    for key in keys:
        suf = key.split(':')[-1]
        if suf.startswith('0.'): continue
        e = (eng.get(key) or '').strip(); p = (pli.get(key) or '').strip()
        if not e and not p: continue
        if done:
            info['dropped_after_finish'] += 1; continue
        if re.search(r'(?:^|\.)0(?:\.\d+)?$', suf):          # section header
            lo = e.lower()
            # Sekhiya: final ruling + its explanation form the Vibhaṅga (as in the For Bhikkhunī deck)
            if 'final ruling' in lo: sec = 'Vib' if code == 'sk' else 'Ruling'
            elif 'ruling' in lo: sec = 'Story'
            elif NONOFF_HDR.search(lo): sec = 'Non'
            elif JATAKA_HDR.search(lo): sec = 'Story'
            elif STORY_HDR.search(lo) and 'case' not in lo: sec = 'Story'
            else:
                sec = 'Vib'
                if started:
                    if e: out['Vibha\u1e45ga'].append(f'<b>{e}</b>')
                    if p: out['P.Vibha\u1e45ga'].append(f'<b>{p}</b>')
                else:
                    info['dropped_leading_headers'].append(e)
            continue
        if sec == 'Ruling': continue
        started = True
        tgt = {'Story': ('Story', 'P.Story'), 'Vib': ('Vibha\u1e45ga', 'P.Vibha\u1e45ga'),
               'Non': ('Non-offence', 'P.Non-offence')}[sec]
        if e: out[tgt[0]].append(e)
        if p: out[tgt[1]].append(p)
        if FINISHED.search(e):
            info['finished_line'] = e; done = True
    return {f: dq(BR.join(v)) for f, v in out.items()}, info

def rules_for(noid):
    noid = re.sub(r'<[^>]+>', '', noid).strip()
    m = re.fullmatch(r'VIN PAT (PA|SA|AN|NP|PC|PD|SK) (\d+)', noid)
    if m and int(m.group(2)) >= 1: return CODE[m.group(1)], [int(m.group(2))]
    m = re.fullmatch(r'VIN PAT SK (\d+) (\d+)', noid)
    if m: return 'sk', [int(m.group(1)), int(m.group(2))]
    return None, []

def story_for(noid):
    code, nums = rules_for(noid)
    if not code: return None, []
    gens = [(n,) + extract(code, n) for n in nums]
    infos = [(f'{code}{n}', i) for n, g, i in gens]
    if any(g is None for n, g, i in gens): return None, infos
    if len(gens) == 1: return gens[0][1], infos
    res = {}
    for f in F6:
        res[f] = HR.join(f'{n}. {g[f]}' for n, g, i in gens if g[f])
    return res, infos

# --------------------------------------------------------------------------- model
def load_templates():
    T = os.path.join(ROOT, 'templates', 'bhikkhu')
    rd = lambda n: open(os.path.join(T, n), encoding='utf-8').read()
    supp = rd('_supplementary.html')
    tm = []
    for name in ('Pali-En', 'En-Pali'):
        tm.append({'Name': name, 'Front': rd(f'{name}_Front.html'),
                   'Back': rd(f'{name}_Back.html').replace('<!--SUPPLEMENTARY-->', supp)})
    return tm, rd('styling.css')

def ensure_model():
    old_fields = inv('modelFieldNames', modelName=OLD_MODEL)
    fields = old_fields + F6
    tm, css = load_templates()
    if NEW_MODEL in inv('modelNames'):
        have = inv('modelFieldNames', modelName=NEW_MODEL)
        if have != fields: raise RuntimeError(f'{NEW_MODEL} exists with other fields: {have}')
        inv('updateModelTemplates', model={'name': NEW_MODEL, 'templates': {t['Name']: {'Front': t['Front'], 'Back': t['Back']} for t in tm}})
        inv('updateModelStyling', model={'name': NEW_MODEL, 'css': css})
        print('model exists: templates + CSS refreshed')
    else:
        inv('createModel', modelName=NEW_MODEL, inOrderFields=fields, css=css, isCloze=False, cardTemplates=tm)
        print('model created:', NEW_MODEL)
    return fields

def card_state(cids):
    keep = ('cardId', 'note', 'ord', 'deckName', 'type', 'queue', 'due', 'interval', 'factor', 'reps', 'lapses')
    return {c['cardId']: {k: c.get(k) for k in keep} for c in inv('cardsInfo', cards=cids)}

# --------------------------------------------------------------------------- test
def run_test():
    """Throw-away note: switch it Pali Sentences -> new model, check cards/scheduling survive."""
    ensure_model()
    tdeck = 'zz Anki-Split note type test'
    inv('createDeck', deck=tdeck)
    flds = {f: '' for f in inv('modelFieldNames', modelName=OLD_MODEL)}
    flds.update({'noID': 'ZZ TEST 1', 'S. Pali': 'test pali', 'S. English': 'test english'})
    nid = inv('addNote', note={'deckName': tdeck, 'modelName': OLD_MODEL, 'fields': flds, 'tags': ['zztest'],
                               'options': {'allowDuplicate': True}})
    try:
        cids = sorted(inv('findCards', query=f'nid:{nid}'))
        inv('setDueDate', cards=cids[:1], days='5!')
        before = card_state(cids)
        new = dict(flds); new['Story'] = 'story <b>x</b>'
        inv('updateNoteModel', note={'id': nid, 'modelName': NEW_MODEL, 'fields': new, 'tags': ['zztest']})
        info = inv('notesInfo', notes=[nid])[0]
        after = card_state(sorted(inv('findCards', query=f'nid:{nid}')))
        print('model after:', info['modelName'], '| Story:', info['fields']['Story']['value'])
        print('cards before:', before)
        print('cards after :', after)
        ok = info['modelName'] == NEW_MODEL and before == after and info['fields']['noID']['value'] == 'ZZ TEST 1'
        print('TEST', 'PASSED' if ok else 'FAILED')
        return ok
    finally:
        inv('deleteNotes', notes=[nid])
        inv('deleteDecks', decks=[tdeck], cardsToo=True)

# --------------------------------------------------------------------------- main
def main():
    if TEST:
        run_test(); return
    nids = inv('findNotes', query=f'deck:"{DECK}"')
    notes = inv('notesInfo', notes=nids)
    models = {n['modelName'] for n in notes}
    rows, staged, problems = [], {}, []
    for n in sorted(notes, key=lambda x: x['noteId']):
        noid = n['fields']['noID']['value']
        st, infos = story_for(noid)
        if infos and st is None: problems.append((noid, infos))
        if st:
            staged[n['noteId']] = st
            for r, i in infos:
                if not i.get('finished_line'): problems.append((noid, f'{r}: no "… is finished." line'))
                if not st['Story'] or not st['Vibha\u1e45ga']: problems.append((noid, f'{r}: empty Story/Vibhaṅga'))
            rows.append((noid, st, infos))
    # preview
    def nk(r):
        return [int(t) if t.isdigit() else t for t in re.split(r'(\d+)', re.sub(r'<[^>]+>', '', r[0]))]
    rows.sort(key=nk)
    L = ['# Bhikkhu Pātimokkha deck — story fields from bilara-data (preview)', '',
         f'Deck `{DECK}`: {len(notes)} notes (note type now: {", ".join(sorted(models))}). '
         f'Notes getting story fields: {len(rows)}. Rules: {sum(len(r[2]) for r in rows)}. Problems: {len(problems)}.', '',
         'Lengths in paragraphs (Story / Vibhaṅga / Non-offence | P.Story / P.Vibhaṅga / P.Non-offence); '
         '"cut" = chapter-end lines left out after the rule\'s "… is finished." line; '
         '"hdr" = chapter-title headings left out before the story.', '',
         '| noID | bilara | paragraphs | cut | hdr |', '| --- | --- | --- | --- | --- |']
    cnt = lambda s: len([x for x in s.split(BR) if x.strip()]) if s else 0
    for noid, st, infos in rows:
        L.append(f'| {noid} | {", ".join(r for r, _ in infos)} | '
                 f'{cnt(st["Story"])} / {cnt(st["Vibhaṅga"])} / {cnt(st["Non-offence"])} \\| '
                 f'{cnt(st["P.Story"])} / {cnt(st["P.Vibhaṅga"])} / {cnt(st["P.Non-offence"])} | '
                 f'{sum(i.get("dropped_after_finish", 0) for _, i in infos)} | '
                 f'{"; ".join(h for _, i in infos for h in i.get("dropped_leading_headers", []))} |')
    L += ['', '## Problems', ''] + [f'- {p[0]}: {p[1]}' for p in problems] + ['', '## Notes without story fields', '',
          ', '.join(sorted(re.sub(r'<[^>]+>', '', n['fields']['noID']['value']) for n in notes if n['noteId'] not in staged))]
    open(os.path.join(ROOT, 'reviews', 'bu_story_import_preview.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print(f'notes {len(notes)} | with stories {len(rows)} | rules {sum(len(r[2]) for r in rows)} | problems {len(problems)}')
    for p in problems: print('  PROBLEM', p)
    if not APPLY:
        print('dry run — preview: reviews/bu_story_import_preview.md'); return
    if problems: raise SystemExit('problems found — not applying')
    if not os.path.exists(os.path.join(ROOT, 'backups', 'bu_deck_before_story.json')):
        raise SystemExit('run scripts/bu_backup.py first')
    fields = ensure_model()
    cids = inv('findCards', query=f'deck:"{DECK}"')
    before = card_state(cids)
    actions = []
    for n in notes:
        new = {k: v['value'] for k, v in n['fields'].items()}
        for f in F6: new[f] = staged.get(n['noteId'], {}).get(f, new.get(f, ''))
        if n['modelName'] == NEW_MODEL:
            actions.append({'action': 'updateNoteFields', 'params': {'note': {'id': n['noteId'], 'fields': {f: new[f] for f in F6}}}})
        else:
            actions.append({'action': 'updateNoteModel', 'params': {'note': {'id': n['noteId'], 'modelName': NEW_MODEL,
                                                                             'fields': new, 'tags': n['tags']}}})
    for i in range(0, len(actions), 50):
        res = inv('multi', actions=actions[i:i + 50])
        bad = [r for r in res if isinstance(r, dict) and r.get('error')]
        if bad: raise RuntimeError(bad[:3])
    # verify
    after_notes = {n['noteId']: n for n in inv('notesInfo', notes=nids)}
    after = card_state(inv('findCards', query=f'deck:"{DECK}"'))
    errs = []
    for n in notes:
        a = after_notes[n['noteId']]
        if a['modelName'] != NEW_MODEL: errs.append((n['noteId'], 'model'))
        for k, v in n['fields'].items():
            if a['fields'][k]['value'] != v['value'] and k not in F6: errs.append((n['noteId'], k))
        for f in F6:
            if a['fields'][f]['value'] != staged.get(n['noteId'], {}).get(f, ''): errs.append((n['noteId'], f))
        if sorted(a['tags']) != sorted(n['tags']): errs.append((n['noteId'], 'tags'))
    if before != after: errs.append(('cards', f'{len(before)} before vs {len(after)} after or scheduling changed'))
    print('verify:', 'OK' if not errs else errs[:20])
    print('notes still on', OLD_MODEL, ':', len(inv('findNotes', query=f'"note:{OLD_MODEL}"')))

if __name__ == '__main__':
    main()
