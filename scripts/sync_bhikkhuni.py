import json
import urllib.request
import re
import sys

from split_deck import _parse_sk_numbered, _parse_sk_alt

# ==========================================
# CONFIGURATION
# ==========================================
SOURCE_DECK = "Pali Bhikkhunī Patimokkha Memorizing"
TARGET_DECK = "Pali Bhikkhunī Patimokkha Memorizing for Bhikkhunī"

MUTABLE_FIELDS = [
    'Pali',
    'Alternative version',
    'English',
    'Alternative English',
    'Bhikkhu_rule_match',
    'Differences_from_Bhikkhu',
]
SK_FIELDS = ['Pali', 'Alternative version', 'English', 'Alternative English']

# Subnotes owned by split_deck.py, NOT by 1:1 sync (splitter re-derives them).
EXCLUDE_FROM_DIRECT_SYNC = [re.compile(r'^BI VIN PAT BI SA 10\.\d+$')]
# ==========================================


def invoke(action, **params):
    """Communicate with AnkiConnect API."""
    requestJson = json.dumps({'action': action, 'params': params, 'version': 6}).encode('utf-8')
    try:
        response = json.loads(urllib.request.urlopen(
            urllib.request.Request('http://127.0.0.1:8766', requestJson)
        ).read())
    except urllib.error.URLError:
        raise Exception("Failed to connect to AnkiConnect. Ensure Anki is open and AnkiConnect is installed.")
    if len(response) != 2:
        raise Exception('Response has an unexpected number of fields')
    if response.get('error'):
        raise Exception(response['error'])
    return response['result']


def source_noid(target_noid):
    """Reverse the noID transform applied by clone_deck.py.
    'BI VIN PAT BI X' -> 'BI VIN PAT X';  'BI VIN BI X' -> 'BI VIN X'."""
    if target_noid.startswith("BI VIN PAT BI "):
        return "BI VIN PAT " + target_noid[len("BI VIN PAT BI "):]
    if target_noid.startswith("BI VIN BI "):
        return "BI VIN " + target_noid[len("BI VIN BI "):]
    return None


def load_deck(deck_name):
    """Fetch all notes from a deck. Returns dict of noID -> note."""
    print(f"Fetching notes from '{deck_name}'...")
    note_ids = invoke('findNotes', query=f'"deck:{deck_name}"')
    if not note_ids:
        raise Exception(f"No notes found in '{deck_name}'")
    notes_info = invoke('notesInfo', notes=note_ids)
    print(f"  {len(notes_info)} notes found.")

    by_noid = {}
    for note in notes_info:
        noid = note['fields'].get('noID', {}).get('value', '').strip()
        if noid:
            by_noid[noid] = note
    return by_noid


def get_val(note, field):
    return note['fields'].get(field, {}).get('value', '').strip()


def raw_val(note, field):
    return note['fields'].get(field, {}).get('value', '')


def excluded(noid):
    return any(p.match(noid) for p in EXCLUDE_FROM_DIRECT_SYNC)


# ==========================================
# SK RECOMPOSITION
# ==========================================
def _pair_alt_eng_first(text):
    """First (odd-numbered) rule's Alternative English: keep the primary option."""
    if not text:
        return ''
    t = text.replace('lower robe {upper robe}', 'lower robe')
    t = t.replace('go {sit}', 'go')
    return t


def _pair_alt_eng_second(text):
    """Expand the collapsed go/sit pair in a source Alternative English entry
    into the second (even-numbered) rule's text.

    Source SK range notes collapse pairs onto the odd rule, e.g.
      1. ... I will wear the lower robe {upper robe} wrapped evenly all around ...
      3. {-being well covered} I will go {sit} well covered in inhabited areas ...
    The even rule is the second option: upper robe / sit.
    """
    if not text:
        return ''
    t = text.replace('lower robe {upper robe}', 'upper robe')
    t = t.replace('go {sit}', 'sit')
    return t


def _sk_endings(text):
    """Un-numbered segments (Santipada group endings such as 'Part One: The 26 Dealing with
    Proper Behavior' after rule 26) keyed by the preceding rule number."""
    out, last = {}, None
    for seg in re.split(r'\s*<br><br>\s*', (text or '').strip()):
        seg = seg.strip()
        m = re.match(r'^(\d+)\.\s', seg)
        if m:
            last = int(m.group(1))
        elif seg and last is not None:
            out[last] = (out[last] + '<br><br>' + seg) if last in out else seg
    return out


def recompose_sk(source, target):
    """Rebuild the target's SK composites / individuals / pairs from the SOURCE
    SK range notes, so edits to a source range (e.g. SK 31-35) flow into the
    combined target notes (SK 31-40, SK 31, SK 31 32, ...). Only touches SK notes
    that have NO 1:1 source counterpart (those are handled by direct sync)."""
    sranges = {}
    for noid, note in source.items():
        m = re.match(r'^BI VIN PAT SK (\d+)-(\d+)$', noid)
        if m:
            sranges[(int(m.group(1)), int(m.group(2)))] = {f: raw_val(note, f) for f in SK_FIELDS}
    if not sranges:
        return []

    rd = {}   # rule number -> parsed fields
    for (lo, hi), vals in sranges.items():
        pm  = _parse_sk_numbered(vals['Pali'])
        am  = _parse_sk_alt(vals['Alternative version'])
        em  = _parse_sk_numbered(vals['English'])
        aem = _parse_sk_numbered(vals['Alternative English'])
        aen = _sk_endings(vals['Alternative English'])
        for n in range(lo, hi + 1):
            rd[n] = {
                'Pali':                pm.get(n, ''),
                'alt_full':            am.get(n, {}).get('full', ''),
                'alt_text':            am.get(n, {}).get('text', ''),
                # Santipada group-ending phrase after rules 26/56/72/75 (Alt Pali only)
                'alt_ending':          am.get(n, {}).get('ending', ''),
                'English':             em.get(n, ''),
                'Alternative English': aem.get(n, ''),
                'alt_eng_ending':      aen.get(n, ''),
            }

    sk0   = {f: raw_val(source['BI VIN PAT SK 0'], f) for f in SK_FIELDS} if 'BI VIN PAT SK 0' in source else None
    concl = {f: raw_val(source['BI VIN PAT SK CONCL'], f) for f in SK_FIELDS} if 'BI VIN PAT SK CONCL' in source else None

    def composite(a, b):
        # Pali / English / Alt English: verbatim join of source-range blocks.
        comps = []
        if a == 0 and sk0:
            comps.append(sk0)
        for (lo, hi) in sorted(sranges):
            if lo >= max(a, 1) and hi <= b:
                comps.append(sranges[(lo, hi)])
        if b == 75 and concl:
            comps.append(concl)
        result = {f: '<br><br>'.join(c[f] for c in comps if c[f]) for f in SK_FIELDS}
        # Alternative version: rebuild per-rule so go/sit pairs are fully expanded.
        alt_parts = []
        # SK 0's Alternative version is empty (card falls back to Pali); keep the opening line
        if a == 0 and sk0 and (sk0.get('Alternative version') or sk0.get('Pali')):
            alt_parts.append(sk0.get('Alternative version') or sk0['Pali'])
        for n in range(max(a, 1), b + 1):
            if n in rd:
                full = rd[n].get('alt_full', '')
                if full:
                    alt_parts.append(full)
                if rd[n].get('alt_ending'):
                    alt_parts.append(rd[n]['alt_ending'])
        if b == 75 and concl and concl.get('Alternative version'):
            alt_parts.append(concl['Alternative version'])
        result['Alternative version'] = '<br><br>'.join(alt_parts)
        return result

    def individual(n):
        r = rd[n]
        alt = r['alt_text'] + (f"<br><br>{r['alt_ending']}" if r.get('alt_ending') else '')
        ae = r['Alternative English'] + (f"<br><br>{r['alt_eng_ending']}" if r.get('alt_eng_ending') else '')
        return {'Pali': r['Pali'], 'Alternative version': alt,
                'English': r['English'], 'Alternative English': ae}

    def pair(n, n2):
        r1, r2 = rd[n], rd[n2]
        ae1 = _pair_alt_eng_first(r1['Alternative English'])
        ae2 = r2['Alternative English'] or _pair_alt_eng_second(r1['Alternative English'])
        return {
            'Pali':                f"{n}. {r1['Pali']}<br><br>{n2}. {r2['Pali']}",
            'Alternative version': '<br><br>'.join(x for x in (
                r1['alt_full'], r1.get('alt_ending', ''),
                r2['alt_full'], r2.get('alt_ending', '')) if x),
            'English':             f"{n}. {r1['English']}<br><br>{n2}. {r2['English']}",
            'Alternative English': '<br><br>'.join(x for x in (
                f"{n}. {ae1}", r1.get('alt_eng_ending', ''),
                f"{n2}. {ae2}", r2.get('alt_eng_ending', '')) if x),
        }

    updates = []
    for noid, note in target.items():
        if not noid.startswith('BI VIN PAT BI '):
            continue
        if source_noid(noid) in source:
            continue  # 1:1 source counterpart -> handled by direct sync
        b = noid[len('BI VIN PAT BI '):]
        mi = re.match(r'^SK (\d+)$', b)
        mp = re.match(r'^SK (\d+) (\d+)$', b)
        mc = re.match(r'^SK (\d+)-(\d+)$', b)
        exp = None
        if mi and int(mi.group(1)) in rd:
            exp = individual(int(mi.group(1)))
        elif mp and int(mp.group(1)) in rd and int(mp.group(2)) in rd:
            exp = pair(int(mp.group(1)), int(mp.group(2)))
        elif mc:
            exp = composite(int(mc.group(1)), int(mc.group(2)))
        if exp is None:
            continue
        changed = {f: v for f, v in exp.items() if raw_val(note, f) != v}
        if changed:
            updates.append({'noid': noid, 'id': note['noteId'], 'fields': changed})
    return updates


def sync():
    source = load_deck(SOURCE_DECK)
    target = load_deck(TARGET_DECK)

    print("\nComparing fields (direct 1:1 sync)...")
    updates = []
    for t_noid, t_note in target.items():
        if excluded(t_noid):
            continue
        src = source_noid(t_noid)
        if src is None or src not in source:
            continue
        s_note = source[src]
        changes = {}
        for field in MUTABLE_FIELDS:
            s_val = get_val(s_note, field)
            t_val = get_val(t_note, field)
            if s_val != t_val:
                changes[field] = s_val
        if changes:
            updates.append({'noid': t_noid, 'id': t_note['noteId'], 'fields': changes})
    print(f"  {len(updates)} note(s) from direct sync.")

    print("\nRecomposing SK combined notes from source ranges...")
    sk_updates = recompose_sk(source, target)
    print(f"  {len(sk_updates)} SK note(s) to recompose.")
    updates += sk_updates

    if not updates:
        print("\nEverything is up to date. No changes needed.")
        return

    print(f"\nFound {len(updates)} note(s) requiring updates:")
    for u in updates[:60]:
        print(f"  - {u['noid']}  →  {', '.join(u['fields'].keys())}")
    if len(updates) > 60:
        print(f"  ... and {len(updates) - 60} more")

    confirm = input("\nProceed with pushing these updates to Anki? (y/n): ")
    if confirm.lower() != 'y':
        print("Operation aborted. No changes made.")
        return

    print("\nPushing updates...")
    total = len(updates)
    errors = 0
    for i, u in enumerate(updates, 1):
        try:
            invoke('updateNoteFields', note={'id': u['id'], 'fields': u['fields']})
        except Exception as e:
            print(f"\n  Error on '{u['noid']}': {e}")
            errors += 1
        sys.stdout.write(f"\rProgress: {i}/{total} ({i/total*100:.1f}%)")
        sys.stdout.flush()

    print(f"\n\nUpdate complete. {total - errors} updated, {errors} errors.")
    print("\a", end="", flush=True)


if __name__ == "__main__":
    sync()
