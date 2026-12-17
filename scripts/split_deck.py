#!/usr/bin/env python3
"""
split_deck.py
Creates missing subrule/split notes in "Pali Bhikkhunī Patimokkha Memorizing for Bhikkhunī"
to match the Bhikkhu Simple deck structure for the 181 common rules.
No LLM/API required: all splits are hard-coded via search keys.
"""

import json
import urllib.request
import re
import os
import sys

# =============================================================================
# CONFIGURATION
# =============================================================================
TARGET_DECK = "Pali Bhikkhunī Patimokkha Memorizing for Bhikkhunī"
SOURCE_DECK = "Pali Bhikkhunī Patimokkha Memorizing"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SIMPLE_FILE = os.path.join(BASE_DIR, "Pali Patimokkha Memorizing Simple.txt")

DIR_PLI_BI = os.path.join(BASE_DIR, "suttacentral sc-data main sc_bilara_data-root_pli_ms_vinaya_pli-tv-bi-vb")
DIR_PLI_BU = os.path.join(BASE_DIR, "suttacentral sc-data main sc_bilara_data-root_pli_ms_vinaya_pli-tv-bu-vb")
DIR_ENG_BI = os.path.join(BASE_DIR, "suttacentral sc-data main sc_bilara_data-translation_en_brahmali_vinaya_pli-tv-bi-vb")
DIR_ENG_BU = os.path.join(BASE_DIR, "suttacentral sc-data main sc_bilara_data-translation_en_brahmali_vinaya_pli-tv-bu-vb")

BI_PREFIX = "BI VIN PAT BI "
TEXT_FIELDS = ['Pali', 'Alternative version', 'English', 'Alternative English']
STORY_FIELDS = ['Story', 'Vibhaṅga', 'Non-offence', 'P.Story', 'P.Vibhaṅga', 'P.Non-offence']

BILARA_CODE_MAP = {'PJ': 'pj', 'SA': 'ss', 'NP': 'np', 'PC': 'pc', 'PD': 'pd', 'SK': 'sk', 'ND': 'nd'}

SK_VAGGA_NAMES = {
    (1, 10):  'Parimaṇḍalavaggo',
    (11, 20): 'Ujjagghikavaggo',
    (21, 30): 'Khambhakatavaggo',
    (31, 40): 'Sakkaccavaggo',
    (41, 50): 'Kabaḷavaggo',
    (51, 60): 'Surusuruvaggo',
    (61, 75): 'Pādukavaggo',
}

# =============================================================================
# SPLIT KEYS  (manually vetted; boundaries follow the Bhikkhu Patimokkha split)
# =============================================================================
# Four key dicts live in split_keys.py:
#   PALI_KEYS, ALT_PALI_KEYS, ENG_KEYS, ALT_ENG_KEYS
#   keyed by (bi_section, bi_rule_num) -> [None, key1, key2, ...]
#   None first element = start of text. Split is SEQUENTIAL (see split_by_keys).
from split_keys import (PALI_KEYS, ALT_PALI_KEYS, ENG_KEYS, ALT_ENG_KEYS,
                        OVERRIDES, CONCL_KEYS)

# Field updates staged for EXISTING subnotes whose splits were previously wrong.
# Each entry: {'noid': str, 'id': noteId, 'fields': {field: new_value, ...}}
UPDATES = []
# Notes to DELETE (subnotes removed by a merge, e.g. SA 14.5).
# Each entry: {'noid': str, 'id': noteId}
DELETIONS = []

# Rules with keys but no Bhikkhu counterpart (subnotes named 1..n directly).
UNIQUE_SPLIT_RULES = {('SA', 10)}

# AS splits: keys for the AS 1-7 range note
# Split into AS 1 (intro), AS 2 (first 3 settlements), AS 3 (last 4 settlements)
AS_PALI_KEYS = [None, 'Sammukhāvinayo dātabbo.', 'Paṭiññāya kāretabbaṁ.']
AS_ENG_KEYS  = [None, 'Resolution face-to-face', 'Acting according to what has been admitted.']

# =============================================================================
# ANKICONNECT
# =============================================================================
def invoke(action, **params):
    payload = json.dumps({'action': action, 'params': params, 'version': 6}).encode('utf-8')
    try:
        resp = json.loads(urllib.request.urlopen(
            urllib.request.Request('http://127.0.0.1:8766', payload)
        ).read())
    except urllib.error.URLError:
        raise Exception("Cannot connect to AnkiConnect — make sure Anki is open.")
    if resp.get('error'):
        raise Exception(resp['error'])
    return resp['result']

# =============================================================================
# BILARA HELPERS
# =============================================================================
def _sort_bilara_keys(keys):
    def _num_key(k):
        suffix = k.split(':')[-1]
        return [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', suffix)]
    return sorted(keys, key=_num_key)

def _extract_bilara_fields(pli_data, eng_data, active_code):
    result = {c: [] for c in STORY_FIELDS}
    section = 'Story'
    past_final = False

    for key in _sort_bilara_keys(eng_data.keys()):
        suffix = key.split(':')[-1]
        if suffix.startswith('0.'):
            continue
        eng = eng_data.get(key, '').strip()
        pli = pli_data.get(key, '').strip()
        if not eng and not pli:
            continue
        is_header = bool(re.search(r'\.0(?:\.\d+)?$', key))
        if is_header:
            lo = eng.lower()
            if re.search(r'(origin story|first sub-story|at verañjā|sub-story)', lo):
                section = 'Story'
            elif re.search(r'(non-offense|non-offences|anāpatti)', lo):
                section = 'Non-offence'
            elif re.search(r'(definitions|permutations|analysis|case studies|vinītavatthu|summary)', lo):
                section = 'Vibhaṅga'
            elif 'final ruling' in lo:
                section = 'Final ruling'
                past_final = True
            elif past_final:
                section = 'Vibhaṅga'
                if eng: result['Vibhaṅga'].append(f"<b>{eng}</b>")
                if pli: result['P.Vibhaṅga'].append(f"<b>{pli}</b>")
            continue
        if section == 'Final ruling' and active_code == 'sk':
            section = 'Vibhaṅga'
            if eng: result['Vibhaṅga'].append(eng)
            if pli: result['P.Vibhaṅga'].append(pli)
            continue
        if section == 'Story':
            if eng: result['Story'].append(eng)
            if pli: result['P.Story'].append(pli)
        elif section == 'Non-offence':
            if eng: result['Non-offence'].append(eng)
            if pli: result['P.Non-offence'].append(pli)
        elif section == 'Vibhaṅga':
            if eng: result['Vibhaṅga'].append(eng)
            if pli: result['P.Vibhaṅga'].append(pli)

    return {k: '<br><br>'.join(v) for k, v in result.items()}

def _find_bilara_file(directory, prefix, code, num):
    if not os.path.isdir(directory):
        return None, False
    exact_start = f"{prefix}-{code}{num}_"
    for fn in os.listdir(directory):
        if fn.startswith(exact_start) and fn.endswith('.json'):
            return os.path.join(directory, fn), False
    pattern = re.compile(rf"^{re.escape(prefix)}-{re.escape(code)}(\d+)-(\d+)_.*\.json$")
    for fn in os.listdir(directory):
        m = pattern.match(fn)
        if m and int(m.group(1)) <= num <= int(m.group(2)):
            return os.path.join(directory, fn), True
    return None, False

def _load_json(path):
    if path and os.path.isfile(path):
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    return None

def _get_bilara_file(bilara_code, num, is_bi):
    prefix = "pli-tv-bi-vb" if is_bi else "pli-tv-bu-vb"
    subfolder = f"{prefix}-{bilara_code}"
    dir_pli = os.path.join(DIR_PLI_BI if is_bi else DIR_PLI_BU, subfolder)
    dir_eng = os.path.join(DIR_ENG_BI if is_bi else DIR_ENG_BU, subfolder)
    pli_path, pli_bundled = _find_bilara_file(dir_pli, prefix, bilara_code, num)
    eng_path, eng_bundled = _find_bilara_file(dir_eng, prefix, bilara_code, num)
    if not pli_path or not eng_path:
        return None, None, False
    return _load_json(pli_path), _load_json(eng_path), eng_bundled

def get_bilara_for_sk(rule_num):
    pli_data, eng_data, is_bundled = _get_bilara_file('sk', rule_num, is_bi=True)
    is_bi = True
    if not pli_data or not eng_data:
        pli_data, eng_data, is_bundled = _get_bilara_file('sk', rule_num, is_bi=False)
        is_bi = False
    if not pli_data or not eng_data:
        return {}
    if not is_bundled:
        pfx = f"pli-tv-{'bi' if is_bi else 'bu'}-vb-sk{rule_num}:"
        pli_data = {k: v for k, v in pli_data.items() if k.startswith(pfx)}
        eng_data = {k: v for k, v in eng_data.items() if k.startswith(pfx)}
    return _extract_bilara_fields(pli_data, eng_data, 'sk')

# =============================================================================
# AUDIO HELPER
# =============================================================================
def make_audio(section, id_str):
    safe = id_str.replace(' ', '_').replace('-', '_')
    return f"[sound:Bi_{section}_{safe}.mp3]", f"[sound:ABi_{section}_{safe}.mp3]"

# =============================================================================
# BHIKKHU SIMPLE LOADER
# =============================================================================
def load_simple_deck():
    simple = {}
    with open(SIMPLE_FILE, encoding='utf-8') as f:
        for line in f:
            line = line.rstrip('\n')
            if line.startswith('#') or not line.strip():
                continue
            cols = line.split('\t')
            noid = cols[0].strip()
            if not noid:
                continue
            simple[noid] = {
                'Name of rule':        cols[1].strip() if len(cols) > 1 else '',
                'Pali':                cols[2].strip() if len(cols) > 2 else '',
                'Alternative version': cols[3].strip() if len(cols) > 3 else '',
                'English':             cols[4].strip() if len(cols) > 4 else '',
                'Alternative English': '',
            }
    return simple

# =============================================================================
# TARGET DECK LOADER
# =============================================================================
def load_target_deck():
    print(f"Fetching notes from '{TARGET_DECK}'...")
    note_ids = invoke('findNotes', query=f'"deck:{TARGET_DECK}"')
    if not note_ids:
        raise Exception(f"No notes found in '{TARGET_DECK}'")
    notes_info = invoke('notesInfo', notes=note_ids)
    print(f"  {len(notes_info)} notes found.")

    all_card_ids = [cid for n in notes_info for cid in n.get('cards', [])]
    cards_info = invoke('cardsInfo', cards=all_card_ids)
    card_to_deck = {c['cardId']: c['deckName'] for c in cards_info}
    note_to_deck = {}
    for n in notes_info:
        cards = n.get('cards', [])
        note_to_deck[n['noteId']] = card_to_deck.get(cards[0], TARGET_DECK) if cards else TARGET_DECK

    notes_by_noid = {}
    for n in notes_info:
        noid = n['fields'].get('noID', {}).get('value', '').strip()
        if noid:
            notes_by_noid[noid] = n

    model_name = notes_info[0].get('modelName', '') if notes_info else ''
    return notes_by_noid, note_to_deck, model_name

def gf(note, field_name):
    return note['fields'].get(field_name, {}).get('value', '').strip()

# =============================================================================
# TEXT SPLITTING HELPERS
# =============================================================================
def clean_edges(s):
    """Strip whitespace, &nbsp;, and <br> tags from BOTH ends of a field value
    (internal line breaks are preserved). Removes the trailing/leading blank
    lines that boundary splitting would otherwise leave behind."""
    if not s:
        return s
    edge = re.compile(r'^(?:\s|&nbsp;|<br\s*/?>)+|(?:\s|&nbsp;|<br\s*/?>)+$', re.IGNORECASE)
    prev = None
    while prev != s:
        prev = s
        s = edge.sub('', s)
    return s


def split_by_keys(text, keys):
    """Split text into N parts using search keys, SEQUENTIALLY.
    keys[0] must be None (= start of text).
    keys[1..N-1] are substrings marking the start of each subsequent part.
    Each key is searched AFTER the previous match, so repeated phrases and
    short keys resolve correctly (e.g. two identical 'Leave this monastery').
    Returns list of stripped strings, length = len(keys).
    Returns None if any key is not found at/after the running cursor.
    """
    if not text:
        return [''] * len(keys)

    positions = []
    cursor = 0
    for key in keys:
        if key is None:
            positions.append(0)
            continue
        idx = text.find(key, cursor)
        if idx == -1:
            return None
        positions.append(idx)
        cursor = idx + len(key)

    # Verify positions are strictly increasing
    for i in range(1, len(positions)):
        if positions[i] <= positions[i - 1]:
            return None

    parts = []
    for i, pos in enumerate(positions):
        end = positions[i + 1] if i + 1 < len(positions) else len(text)
        parts.append(clean_edges(text[pos:end].strip()))
    return parts


def split_at_double_br(text):
    """Split text at first '<br><br>' occurrence. Returns [part1, part2] or None."""
    if not text:
        return None
    idx = text.find('<br><br>')
    if idx == -1:
        return None
    return [text[:idx].strip(), text[idx + len('<br><br>'):].strip()]


def split_fields(parent_note, pali_keys, alt_pali_keys, eng_keys, alt_eng_keys,
                 n_subs, label='', overrides=None):
    """Split all four text fields of a parent note, each with its own key set.

    pali_keys      -> 'Pali'
    alt_pali_keys  -> 'Alternative version'   (pass pali_keys to reuse)
    eng_keys       -> 'English'
    alt_eng_keys   -> 'Alternative English'   (pass eng_keys to reuse;
                                               pass None to NOT split, i.e.
                                               keep whole text on sub 1 —
                                               used for truncated source data)
    overrides      -> {field: [part1, part2, ...]} exact per-part text that
                      wins over key-splitting (used where English word order
                      does not match the Pali and needs bracketing).

    A key list shorter than n_subs fills the leading subs and leaves the
    trailing subs empty (correct for sources missing later subrules).
    Returns list of n_subs dicts with TEXT_FIELDS keys.
    """
    overrides = overrides or {}
    pali = gf(parent_note, 'Pali')
    alt  = gf(parent_note, 'Alternative version')
    eng  = gf(parent_note, 'English')
    ae   = gf(parent_note, 'Alternative English')

    def do_split(text, keys, field_label, field_name):
        if field_name in overrides:           # manual per-part override
            parts = [clean_edges(p) for p in overrides[field_name]]
            while len(parts) < n_subs:
                parts.append('')
            return parts
        if not text:
            return [''] * n_subs
        if keys is None:                      # explicit: do not split
            return [clean_edges(text)] + [''] * (n_subs - 1)
        result = split_by_keys(text, keys)
        if result is None:
            for i, k in enumerate(keys):
                if k and k not in text:
                    print(f"    WARNING [{label}] {field_label}: key {i} not found: {k[:60]!r}")
            return [clean_edges(text)] + [''] * (n_subs - 1)
        # pad trailing subs when fewer keys than subrules (truncated source)
        while len(result) < n_subs:
            result.append('')
        if len(result) > n_subs:
            print(f"    WARNING [{label}] {field_label}: {len(result)} parts > {n_subs} subs")
        return result

    pali_parts = do_split(pali, pali_keys,     'Pali',    'Pali')
    alt_parts  = do_split(alt,  alt_pali_keys, 'AltPali', 'Alternative version')
    eng_parts  = do_split(eng,  eng_keys,      'Eng',     'English')
    ae_parts   = do_split(ae,   alt_eng_keys,  'AltEng',  'Alternative English')

    result = []
    for i in range(n_subs):
        result.append({
            'Pali':                pali_parts[i],
            'Alternative version': alt_parts[i],
            'English':             eng_parts[i],
            'Alternative English': ae_parts[i],
        })
    return result

# =============================================================================
# NOTE BUILDER
# =============================================================================
def build_note(noid, fields_dict, deck, anchor_noid, seq, tags):
    return {
        'noid':   noid,
        'deck':   deck,
        'anchor': anchor_noid,
        'seq':    seq,
        'fields': fields_dict,
        'tags':   tags,
    }

def base_fields_from_parent(parent_note, section_code):
    return {
        'noID':                      '',
        'Name of rule':              gf(parent_note, 'Name of rule'),
        'Pali':                      '',
        'Alternative version':       '',
        'Bhikkhu_rule_match':        gf(parent_note, 'Bhikkhu_rule_match'),
        'Differences_from_Bhikkhu':  gf(parent_note, 'Differences_from_Bhikkhu'),
        'English':                   '',
        'Group':                     gf(parent_note, 'Group'),
        'Vagga name':                gf(parent_note, 'Vagga name'),
        'Audio_Sudinna':             '',
        'order':                     '0',
        'Story':                     '',
        'Vibhaṅga':                  '',
        'Non-offence':               '',
        'P.Story':                   '',
        'P.Vibhaṅga':                '',
        'P.Non-offence':             '',
        'Alternative Sound':         '',
        'Alternative English':       '',
    }

# =============================================================================
# SK PROCESSING
# =============================================================================
def _sk_vagga_range(rule_num):
    for (s, e) in SK_VAGGA_NAMES:
        if s <= rule_num <= e:
            return (s, e)
    return None

def _parse_sk_numbered(text):
    if not text:
        return {}
    out = {}
    for seg in re.split(r'\s*<br><br>\s*', text.strip()):
        seg = seg.strip()
        m = re.match(r'^(\d+)\.\s+(.+)$', seg, re.DOTALL)
        if m:
            out[int(m.group(1))] = m.group(2).strip()
    return out

def _pair_alt_eng_first(text):
    """First (odd-numbered) rule's Alternative English: keep the primary option."""
    if not text:
        return ''
    t = text.replace('lower robe {upper robe}', 'lower robe')
    t = t.replace('go {sit}', 'go')
    return t

def _pair_alt_eng_second(text):
    """Second (even-numbered) rule's Alternative English from a collapsed pair entry."""
    if not text:
        return ''
    t = text.replace('lower robe {upper robe}', 'upper robe')
    t = t.replace('go {sit}', 'sit')
    return t

def _parse_sk_alt(text):
    """Parse the Alternative version field of a source SK range note.

    Handles the collapsed pair format used for go/sit rule pairs (SK 1-24):
      17. {-swinging the arms} I will not go {sit} swinging the arms …
      18.
    The 'primary {alt}' pattern in the body is expanded into two separate
    entries so both rules get their own complete sentence:
      17 → "I will not go swinging the arms …"
      18 → "I will not sit swinging the arms …"
    Rules without this pattern are returned as-is.

    Group-ending phrases (Santipada: 'Chabbīsati-sāruppā' after 26,
    'Samatiṁsa-bhojana-paṭisaṁyuttā' after 56, 'Soḷasa-dhammadesana-paṭisaṁyuttā'
    after 72, 'Tayo pakiṇṇakā' after 75) are un-numbered segments. They are
    attached to the preceding rule as out[n]['ending'] so they are not lost.
    """
    if not text:
        return {}
    out = {}
    last_rule = None
    for seg in re.split(r'\s*<br><br>\s*', text.strip()):
        seg = seg.strip()
        if seg and last_rule is not None and not re.match(r'^\d+\.', seg):
            prev = out[last_rule].get('ending', '')
            out[last_rule]['ending'] = (prev + '<br><br>' + seg) if prev else seg
            continue
        m = re.match(r'^(\d+)\.\s+\{([^}]+)\}\s*(.*)', seg, re.DOTALL)
        if m:
            rule_n = int(m.group(1))
            name   = m.group(2).strip()
            body   = m.group(3).strip()
            pm = re.search(r'(\S+)\s+\{(\S+)\}', body)
            if pm:
                v1, v2 = pm.group(1), pm.group(2)
                # Rule N: keep v1, drop " {v2}"
                text_n  = body[:pm.end(1)] + body[pm.end()]
                full_n  = f"{rule_n}. {{{name}}} {text_n}"
                out[rule_n] = {'name': name, 'text': text_n, 'full': full_n}
                # Rule N+1: replace "v1 {v2}" with just v2
                text_n1 = body[:pm.start()] + v2 + body[pm.end()]
                full_n1 = f"{rule_n + 1}. {{{name}}} {text_n1}"
                out[rule_n + 1] = {'name': name, 'text': text_n1, 'full': full_n1}
                last_rule = rule_n + 1
            else:
                out[rule_n] = {'name': name, 'text': body, 'full': seg}
                last_rule = rule_n
            continue
        m2 = re.match(r'^(\d+)\.\s+(.+)$', seg, re.DOTALL)
        if m2:
            out[int(m2.group(1))] = {'name': '', 'text': m2.group(2).strip(), 'full': seg}
            last_rule = int(m2.group(1))
    return out

def _first_range_noid_of_vagga(vagga_start, vagga_end, range_noid_map):
    candidates = sorted(
        [k for k in range_noid_map if k[0] >= vagga_start and k[1] <= vagga_end],
        key=lambda k: k[0]
    )
    return range_noid_map[candidates[0]] if candidates else None

def process_sk(simple, target, note_to_deck):
    new_notes = []

    range_noid_map = {}
    for noid in target:
        m = re.match(r'^BI VIN PAT BI SK (\d+)-(\d+)$', noid)
        if m:
            range_noid_map[(int(m.group(1)), int(m.group(2)))] = noid

    if not range_noid_map:
        print("  SK: No range notes found in target. Skipping.")
        return []

    rule_data = {}
    for (rng_start, rng_end), range_noid in sorted(range_noid_map.items()):
        note = target[range_noid]
        pali_map    = _parse_sk_numbered(gf(note, 'Pali'))
        alt_map     = _parse_sk_alt(gf(note, 'Alternative version'))
        eng_map     = _parse_sk_numbered(gf(note, 'English'))
        alt_eng_map = _parse_sk_numbered(gf(note, 'Alternative English'))
        vagga       = gf(note, 'Vagga name') or gf(note, 'Name of rule')

        for n in range(rng_start, rng_end + 1):
            rule_data[n] = {
                'Pali':                pali_map.get(n, ''),
                'alt_full':            alt_map.get(n, {}).get('full', ''),
                'alt_text':            alt_map.get(n, {}).get('text', ''),
                'name':                alt_map.get(n, {}).get('name', ''),
                'English':             eng_map.get(n, ''),
                'Alternative English': alt_eng_map.get(n, ''),
                'vagga':               vagga,
                'range_noid':          range_noid,
            }

    sk0_noid = BI_PREFIX + 'SK 0'

    print("  SK: Creating pair and individual notes...")
    created_pairs = 0
    created_indiv = 0

    pair_alt_eng_first = _pair_alt_eng_first
    pair_alt_eng_second = _pair_alt_eng_second
    for n in range(1, 76):
        if n not in rule_data:
            continue
        vagra = _sk_vagga_range(n)
        if not vagra:
            continue
        first_range_noid = _first_range_noid_of_vagga(vagra[0], vagra[1], range_noid_map)
        if not first_range_noid:
            continue
        deck = note_to_deck.get(target[first_range_noid]['noteId'], TARGET_DECK)
        tags = target[first_range_noid].get('tags', [])

        is_pair_start = (n <= 23 and n % 2 == 1 and (n + 1) in rule_data)

        if is_pair_start:
            n2 = n + 1
            id_str = f"{n} {n2}"
            noid = BI_PREFIX + f"SK {id_str}"
            if noid in target:
                continue

            r1, r2 = rule_data[n], rule_data[n2]
            pali  = f"{n}. {r1['Pali']}<br><br>{n2}. {r2['Pali']}"   if r1['Pali'] or r2['Pali'] else ''
            eng   = f"{n}. {r1['English']}<br><br>{n2}. {r2['English']}" if r1['English'] or r2['English'] else ''
            ae1   = pair_alt_eng_first(r1['Alternative English'])
            ae2   = r2['Alternative English'] or pair_alt_eng_second(r1['Alternative English'])
            ae    = f"{n}. {ae1}<br><br>{n2}. {ae2}" if ae1 or ae2 else ''
            alt_parts = [x for x in [r1['alt_full'], r2['alt_full']] if x]
            alt   = '<br><br>'.join(alt_parts)

            bilara = get_bilara_for_sk(n)
            aud, aaud = make_audio('SK', id_str)
            fields = {
                'noID': noid, 'Name of rule': r1['name'], 'Pali': pali,
                'Alternative version': alt, 'Bhikkhu_rule_match': '',
                'Differences_from_Bhikkhu': '', 'English': eng,
                'Group': 'Sekhiyā', 'Vagga name': r1['vagga'],
                'Audio_Sudinna': aud, 'order': '0',
                'Story':         bilara.get('Story', ''),
                'Vibhaṅga':      bilara.get('Vibhaṅga', ''),
                'Non-offence':   bilara.get('Non-offence', ''),
                'P.Story':       bilara.get('P.Story', ''),
                'P.Vibhaṅga':    bilara.get('P.Vibhaṅga', ''),
                'P.Non-offence': bilara.get('P.Non-offence', ''),
                'Alternative Sound': aaud, 'Alternative English': ae,
            }
            new_notes.append(build_note(noid, fields, deck, first_range_noid, n, tags))
            created_pairs += 1

        elif n >= 25:
            id_str = str(n)
            noid = BI_PREFIX + f"SK {id_str}"
            if noid in target:
                continue

            r = rule_data[n]
            bilara = get_bilara_for_sk(n)
            aud, aaud = make_audio('SK', id_str)
            fields = {
                'noID': noid, 'Name of rule': r['name'],
                'Pali': r['Pali'], 'Alternative version': r['alt_text'],
                'Bhikkhu_rule_match': '', 'Differences_from_Bhikkhu': '',
                'English': r['English'], 'Group': 'Sekhiyā',
                'Vagga name': r['vagga'], 'Audio_Sudinna': aud, 'order': '0',
                'Story':         bilara.get('Story', ''),
                'Vibhaṅga':      bilara.get('Vibhaṅga', ''),
                'Non-offence':   bilara.get('Non-offence', ''),
                'P.Story':       bilara.get('P.Story', ''),
                'P.Vibhaṅga':    bilara.get('P.Vibhaṅga', ''),
                'P.Non-offence': bilara.get('P.Non-offence', ''),
                'Alternative Sound': aaud, 'Alternative English': r['Alternative English'],
            }
            new_notes.append(build_note(noid, fields, deck, first_range_noid, n, tags))
            created_indiv += 1

    print(f"    Created {created_pairs} pair notes and {created_indiv} individual notes.")

    print("  SK: Creating vagga composite notes...")
    vagga_ranges = [(0, 10), (21, 30), (31, 40), (41, 50), (51, 60), (61, 75)]

    for (v_start, v_end) in vagga_ranges:
        vagga_noid = BI_PREFIX + f"SK {v_start}-{v_end}"
        if vagga_noid in target:
            print(f"    SK {v_start}-{v_end} already exists — skipping.")
            continue

        vagga_name = SK_VAGGA_NAMES.get(_sk_vagga_range(1 if v_start == 0 else v_start), '')

        if v_start == 0:
            source_noids = [sk0_noid] + [
                range_noid_map[k] for k in sorted(range_noid_map)
                if k[0] >= 1 and k[1] <= 10
            ]
            anchor_noid = range_noid_map.get((1, 10))
        elif v_end == 75:
            source_noids = [
                range_noid_map[k] for k in sorted(range_noid_map)
                if k[0] >= 61 and k[1] <= 75
            ]
            concl_noid = BI_PREFIX + 'SK CONCL'
            if concl_noid in target:
                source_noids.append(concl_noid)
            anchor_noid = _first_range_noid_of_vagga(61, 75, range_noid_map)
        else:
            source_noids = [
                range_noid_map[k] for k in sorted(range_noid_map)
                if k[0] >= v_start and k[1] <= v_end
            ]
            anchor_noid = _first_range_noid_of_vagga(v_start, v_end, range_noid_map)

        if not anchor_noid:
            print(f"    SK {v_start}-{v_end}: no anchor found — skipping.")
            continue

        combined = {f: [] for f in TEXT_FIELDS}
        for src_noid in source_noids:
            if src_noid not in target:
                continue
            for f in TEXT_FIELDS:
                val = gf(target[src_noid], f)
                if val:
                    combined[f].append(val)

        deck = note_to_deck.get(target[anchor_noid]['noteId'], TARGET_DECK)
        tags = target[anchor_noid].get('tags', [])
        aud, aaud = make_audio('SK', f"{v_start}-{v_end}")
        fields = {
            'noID': vagga_noid, 'Name of rule': vagga_name,
            'Pali':               '<br><br>'.join(combined['Pali']),
            'Alternative version':'<br><br>'.join(combined['Alternative version']),
            'Bhikkhu_rule_match': '', 'Differences_from_Bhikkhu': '',
            'English':            '<br><br>'.join(combined['English']),
            'Group': 'Sekhiyā', 'Vagga name': vagga_name,
            'Audio_Sudinna': aud, 'order': '0',
            'Story': '', 'Vibhaṅga': '', 'Non-offence': '',
            'P.Story': '', 'P.Vibhaṅga': '', 'P.Non-offence': '',
            'Alternative Sound': aaud,
            'Alternative English': '<br><br>'.join(combined['Alternative English']),
        }
        new_notes.append(build_note(vagga_noid, fields, deck, anchor_noid, 999, tags))
        print(f"    Created SK {v_start}-{v_end}.")

    return new_notes

# =============================================================================
# AS PROCESSING  (split AS 1-7 into AS 1, AS 2, AS 3)
# =============================================================================
def process_as(simple, target, note_to_deck):
    new_notes = []
    as_range_noid = BI_PREFIX + 'AS 1-7'
    if as_range_noid not in target:
        print("  AS: 'AS 1-7' not found in target — skipping.")
        return []

    labels = ['AS 1', 'AS 2', 'AS 3']
    existing = sum(1 for lbl in labels if (BI_PREFIX + lbl) in target)
    if existing == 3:
        print("  AS: AS 1/2/3 already exist — skipping.")
        return []

    range_note = target[as_range_noid]
    n_subs = 3

    # AS 1-7 Alt Pali / Alt English (if present) reuse the primary key sets.
    splits = split_fields(range_note, AS_PALI_KEYS, AS_PALI_KEYS,
                          AS_ENG_KEYS, AS_ENG_KEYS, n_subs, 'AS')

    deck = note_to_deck.get(range_note['noteId'], TARGET_DECK)
    tags = range_note.get('tags', [])

    for i, (lbl, split) in enumerate(zip(labels, splits)):
        noid = BI_PREFIX + lbl
        if noid in target:
            continue
        num = lbl.split()[-1]
        aud, aaud = make_audio('AS', num)
        fields = {
            'noID': noid,
            'Name of rule':        gf(range_note, 'Name of rule'),
            'Pali':                split.get('Pali', ''),
            'Alternative version': split.get('Alternative version', ''),
            'Bhikkhu_rule_match':  gf(range_note, 'Bhikkhu_rule_match'),
            'Differences_from_Bhikkhu': gf(range_note, 'Differences_from_Bhikkhu'),
            'English':             split.get('English', ''),
            'Group':               gf(range_note, 'Group'),
            'Vagga name':          '',
            'Audio_Sudinna':       aud, 'order': '0',
            'Story': '', 'Vibhaṅga': '', 'Non-offence': '',
            'P.Story': '', 'P.Vibhaṅga': '', 'P.Non-offence': '',
            'Alternative Sound':   aaud,
            'Alternative English': split.get('Alternative English', ''),
        }
        new_notes.append(build_note(noid, fields, deck, as_range_noid, i, tags))

    print(f"  AS: Created {len(new_notes)} notes.")
    return new_notes

# =============================================================================
# GENERIC SUBRULE PROCESSOR  (PJ, SA, NP, PC)
# =============================================================================
def process_section(bi_section, bu_simple_prefix, simple, target, note_to_deck):
    """For every integer-numbered Bi note whose Bhikkhu counterpart has subrules,
    split the four text fields and CREATE missing subnotes / UPDATE existing ones
    (existing subnotes may carry the previous, incorrect split)."""
    new_notes = []
    prefix = BI_PREFIX + bi_section + ' '

    integer_noids = sorted(
        [noid for noid in target if noid.startswith(prefix)
         and re.match(rf'^{re.escape(prefix)}(\d+)$', noid)],
        key=lambda x: int(x[len(prefix):])
    )

    for parent_noid in integer_noids:
        n_str = parent_noid[len(prefix):]
        bi_num = int(n_str)
        parent_note = target[parent_noid]
        key = (bi_section, bi_num)

        pali_keys = PALI_KEYS.get(key)
        if pali_keys is None:
            continue  # not a rule we split

        n_subs = len(pali_keys)   # keys are authoritative for the part count

        # Subnote suffixes: preserve the Bhikkhu numbering where a counterpart
        # exists (handles non-contiguous cases like PC 149 -> 71.1/71.3/71.4);
        # otherwise (rules unique to Bhikkhunī, e.g. SA 10) number 1..n.
        suffixes = None
        bu_match_str = gf(parent_note, 'Bhikkhu_rule_match')
        m = re.search(r'(\d+)\s*$', bu_match_str or '')
        if m and key not in UNIQUE_SPLIT_RULES:
            bu_noid_base = f"VIN PAT {bu_simple_prefix} {int(m.group(1))}"
            bu_sub_noids = sorted(
                [k for k in simple if re.match(rf'^{re.escape(bu_noid_base)}\.\d+$', k)],
                key=lambda x: int(x.rsplit('.', 1)[-1]))
            if len(bu_sub_noids) >= n_subs:
                suffixes = [b.rsplit('.', 1)[-1] for b in bu_sub_noids[:n_subs]]
        if suffixes is None:
            suffixes = [str(i + 1) for i in range(n_subs)]

        # Per-field key sets, with fallbacks
        alt_pali_keys = ALT_PALI_KEYS.get(key, pali_keys)
        eng_keys      = ENG_KEYS.get(key, pali_keys)
        alt_eng_keys  = ALT_ENG_KEYS[key] if key in ALT_ENG_KEYS else eng_keys
        rule_overrides = OVERRIDES.get(key)

        print(f"  {bi_section} {n_str}: splitting into {n_subs} parts...")
        splits = split_fields(parent_note, pali_keys, alt_pali_keys,
                              eng_keys, alt_eng_keys, n_subs,
                              label=f"{bi_section} {n_str}", overrides=rule_overrides)

        deck = note_to_deck.get(parent_note['noteId'], TARGET_DECK)
        tags = parent_note.get('tags', [])

        generated = set()
        for i, (sub_x, split) in enumerate(zip(suffixes, splits)):
            sub_noid = f"{parent_noid}.{sub_x}"
            generated.add(sub_noid)
            new_text = {
                'Pali':                split.get('Pali', ''),
                'Alternative version': split.get('Alternative version', ''),
                'English':             split.get('English', ''),
                'Alternative English': split.get('Alternative English', ''),
            }
            if sub_noid in target:
                existing = target[sub_noid]
                changed = {f: v for f, v in new_text.items() if gf(existing, f) != v}
                if changed:
                    UPDATES.append({'noid': sub_noid, 'id': existing['noteId'],
                                    'fields': changed})
                continue
            # New subnote: anchor after the previous sibling so it sorts correctly.
            anchor = f"{parent_noid}.{suffixes[i-1]}" if i > 0 else parent_noid
            aud, aaud = make_audio(bi_section, f"{n_str}.{sub_x}")
            fields = base_fields_from_parent(parent_note, bi_section)
            fields.update({'noID': sub_noid, 'Audio_Sudinna': aud,
                           'Alternative Sound': aaud})
            fields.update(new_text)
            new_notes.append(build_note(sub_noid, fields, deck, anchor, i, tags))

        # Delete existing subnotes no longer produced (e.g. SA 14.5 after a merge).
        for k in target:
            if re.match(rf'^{re.escape(parent_noid)}\.\d+$', k) and k not in generated:
                DELETIONS.append({'noid': k, 'id': target[k]['noteId']})

    return new_notes

# =============================================================================
# CONCL SUBNOTES  (PJ CONCL.1/2 and SA CONCL.1/2)
# =============================================================================
def process_concl(bi_section, target, note_to_deck):
    """Split the CONCL ('ending') note using CONCL_KEYS (boundaries follow the
    Bhikkhu PA/SA ending split). Creates missing subnotes, updates existing ones,
    deletes any beyond the current part count."""
    new_notes = []
    bi_concl_noid = BI_PREFIX + bi_section + ' CONCL'
    if bi_concl_noid not in target:
        print(f"  {bi_section} CONCL: not found in target — skipping.")
        return []
    ck = CONCL_KEYS.get(bi_section)
    if not ck:
        print(f"  {bi_section} CONCL: no CONCL keys defined — skipping.")
        return []

    concl_note = target[bi_concl_noid]
    deck = note_to_deck.get(concl_note['noteId'], TARGET_DECK)
    tags = concl_note.get('tags', [])
    n_subs = len(ck['Pali'])

    # Split each field with its own CONCL key list.
    field_parts = {}
    for field in TEXT_FIELDS:
        text = gf(concl_note, field)
        if not text:
            field_parts[field] = [''] * n_subs
            continue
        r = split_by_keys(text, ck[field])
        if r is None:
            print(f"  {bi_section} CONCL [{field}]: keys failed — whole text on part 1.")
            r = [clean_edges(text)] + [''] * (n_subs - 1)
        while len(r) < n_subs:
            r.append('')
        field_parts[field] = r

    generated = set()
    for i in range(n_subs):
        sub_x = str(i + 1)
        sub_noid = f"{bi_concl_noid}.{sub_x}"
        generated.add(sub_noid)
        new_text = {f: field_parts[f][i] for f in TEXT_FIELDS}
        if sub_noid in target:
            existing = target[sub_noid]
            changed = {f: v for f, v in new_text.items() if gf(existing, f) != v}
            if changed:
                UPDATES.append({'noid': sub_noid, 'id': existing['noteId'], 'fields': changed})
            continue
        anchor = f"{bi_concl_noid}.{i}" if i > 0 else bi_concl_noid
        aud, aaud = make_audio(bi_section, f"CONCL.{sub_x}")
        fields = base_fields_from_parent(concl_note, bi_section)
        fields.update({
            'noID': sub_noid, 'Vagga name': '',
            'Audio_Sudinna': aud, 'Alternative Sound': aaud,
        })
        fields.update(new_text)
        new_notes.append(build_note(sub_noid, fields, deck, anchor, i, tags))

    for k in target:
        if re.match(rf'^{re.escape(bi_concl_noid)}\.\d+$', k) and k not in generated:
            DELETIONS.append({'noid': k, 'id': target[k]['noteId']})

    print(f"  {bi_section} CONCL: {len(new_notes)} new, updates/deletes staged.")
    return new_notes

# =============================================================================
# EDGE TIDY  (strip trailing/leading <br> blank lines from split-produced notes)
# =============================================================================
def _target_to_source_noid(t):
    """Reverse of clone_deck's transform. Returns the source noID, or None."""
    if t.startswith("BI VIN PAT BI "):
        return "BI VIN PAT " + t[len("BI VIN PAT BI "):]
    if t.startswith("BI VIN BI "):
        return "BI VIN " + t[len("BI VIN "):]
    return t

def tidy_split_edges(target, source_noids, already_staged):
    """Strip leading/trailing <br>/whitespace from the four text fields of every
    SPLIT-PRODUCED target note (AS 1/2/3, SK pairs/individuals/composites, CONCL
    subnotes, and any .N subnote not already re-split). Notes that have a 1:1
    source counterpart (sync-owned parents) are left untouched — their edges come
    from the source and are sync's concern. Creates nothing. Stages into UPDATES."""
    count = 0
    for noid, note in target.items():
        if noid in already_staged:
            continue
        if _target_to_source_noid(noid) in source_noids:
            continue  # sync-owned parent
        changed = {}
        for f in TEXT_FIELDS:
            raw = note['fields'].get(f, {}).get('value', '')
            cleaned = clean_edges(raw)
            if cleaned != raw:
                changed[f] = cleaned
        if changed:
            UPDATES.append({'noid': noid, 'id': note['noteId'], 'fields': changed})
            count += 1
    return count

# =============================================================================
# ORDER COMPUTATION
# =============================================================================
def _order_base(noid):
    """Family base of a noid (strip a trailing .N subnote suffix)."""
    return re.sub(r'\.\d+$', '', noid)


def _order_rank(noid):
    """Within-family rank: subnote .N -> N (ascending); parent/standalone -> last.
    Convention (observed in deck): subnotes come first, then the parent card."""
    m = re.search(r'\.(\d+)$', noid)
    return int(m.group(1)) if m else 10**9


def compute_final_orders(target, new_notes, deleted_ids=None):
    """Renumber the 'order' field contiguously (1..N) with a CANONICAL sort:
    families (a parent note + its .N subnotes) keep their current global position
    (taken from the parent's order), and within each family the subnotes are
    ordered .1, .2, ..., .N followed by the parent. This is deterministic and
    self-healing — it fixes swapped subnotes, order-0 notes, and correctly places
    new subnotes regardless of their prior/anchor state.

    Returns {note_id: new_order_str} for existing notes whose order changes;
    sets 'order' on new_notes in place."""
    deleted_ids = deleted_ids or set()

    # entries: [noid, note_id_or_None, current_order_or_None]
    entries = []
    for noid, note in target.items():
        if note['noteId'] in deleted_ids:
            continue
        try:
            o = int(gf(note, 'order') or '0')
        except ValueError:
            o = 0
        entries.append([noid, note['noteId'], o])
    for nn in new_notes:
        entries.append([nn['noid'], None, None])

    # Family position = order of the family's base (parent/standalone) note.
    base_order = {}
    for noid, _nid, o in entries:
        if _order_base(noid) == noid and o is not None:
            base_order[noid] = o

    def family_pos(noid):
        b = _order_base(noid)
        if b in base_order:
            return base_order[b]
        cand = [o for (n, _i, o) in entries if _order_base(n) == b and o is not None]
        return min(cand) if cand else 0

    entries.sort(key=lambda e: (family_pos(e[0]), _order_rank(e[0]), e[0]))

    new_by_noid = {nn['noid']: nn for nn in new_notes}
    order_updates = {}
    for i, (noid, note_id, old_order) in enumerate(entries, 1):
        if note_id is None:
            new_by_noid[noid]['fields']['order'] = str(i)
        elif old_order != i:
            order_updates[note_id] = str(i)
    return order_updates

# =============================================================================
# MAIN
# =============================================================================
def main():
    simple = load_simple_deck()
    print(f"Loaded {len(simple)} notes from Bhikkhu Simple deck.")

    target, note_to_deck, model_name = load_target_deck()
    print(f"Model: {model_name}\n")

    all_new_notes = []

    print("=== SK ===")
    all_new_notes += process_sk(simple, target, note_to_deck)

    # AS: notes AS 1/2/3 are curated and preserved as-is — no creation here.
    # (They are edge-tidied by the pass below like any other split note.)

    print("\n=== PJ subrules ===")
    all_new_notes += process_section('PJ', 'PA', simple, target, note_to_deck)

    print("\n=== PJ CONCL ===")
    all_new_notes += process_concl('PJ', target, note_to_deck)

    print("\n=== SA subrules ===")
    all_new_notes += process_section('SA', 'SA', simple, target, note_to_deck)

    print("\n=== SA CONCL ===")
    all_new_notes += process_concl('SA', target, note_to_deck)

    print("\n=== NP subrules ===")
    all_new_notes += process_section('NP', 'NP', simple, target, note_to_deck)

    print("\n=== PC subrules ===")
    all_new_notes += process_section('PC', 'PC', simple, target, note_to_deck)

    print("\n=== Tidy edges (remove trailing/leading blank lines) ===")
    src_ids = invoke('findNotes', query=f'"deck:{SOURCE_DECK}"')
    source_noids = set()
    if src_ids:
        for n in invoke('notesInfo', notes=src_ids):
            sn = n['fields'].get('noID', {}).get('value', '').strip()
            if sn:
                source_noids.add(sn)
    staged = {u['noid'] for u in UPDATES} | {nn['noid'] for nn in all_new_notes}
    tidied = tidy_split_edges(target, source_noids, staged)
    print(f"  {tidied} split note(s) had blank-line edges to clean.")

    # Compute order renumber BEFORE the early-exit check so that order-only
    # corrections (e.g. swapped subnotes, order=0 notes) are never skipped.
    deleted_ids = {d['id'] for d in DELETIONS}
    print("\nComputing full contiguous order renumbering...")
    order_updates = compute_final_orders(target, all_new_notes, deleted_ids)
    print(f"  {len(order_updates)} existing notes will have their order field updated.")

    if not all_new_notes and not UPDATES and not DELETIONS and not order_updates:
        print("\nNothing to do — all subnotes exist, splits are current, orders are correct.")
        return

    print(f"\n{'='*60}")
    print(f"New notes to create:              {len(all_new_notes)}")
    print(f"Existing subnotes to re-split:    {len(UPDATES)}")
    print(f"Subnotes to delete (merged away): {len(DELETIONS)}")
    print(f"Order corrections:                {len(order_updates)}")
    if all_new_notes:
        print("\nNew notes:")
        for nn in all_new_notes[:30]:
            pali_preview = nn['fields'].get('Pali', '')[:70].replace('\n', ' ')
            print(f"  [{nn['deck'].split('::')[-1]}]  {nn['noid']}  |  {pali_preview!r}")
        if len(all_new_notes) > 30:
            print(f"  ... and {len(all_new_notes) - 30} more")
    if DELETIONS:
        print("\nDeletions:")
        for d in DELETIONS:
            print(f"  {d['noid']}")
    if UPDATES:
        print("\nRe-split updates (first 40):")
        for u in UPDATES[:40]:
            print(f"  {u['noid']}  ->  {', '.join(u['fields'].keys())}")
        if len(UPDATES) > 40:
            print(f"  ... and {len(UPDATES) - 40} more")

    confirm = input("\nProceed? (y/n): ")
    if confirm.lower() != 'y':
        print("Aborted.")
        return

    if all_new_notes:
        unique_decks = sorted(set(nn['deck'] for nn in all_new_notes))
        for deck in unique_decks:
            invoke('createDeck', deck=deck)

        print(f"\nAdding {len(all_new_notes)} new notes...")
        errors = 0
        for i, nn in enumerate(all_new_notes, 1):
            try:
                invoke('addNote', note={
                    'deckName':  nn['deck'],
                    'modelName': model_name,
                    'fields':    nn['fields'],
                    'tags':      nn['tags'],
                })
            except Exception as e:
                print(f"\n  Error adding '{nn['noid']}': {e}")
                errors += 1
            if i % 10 == 0 or i == len(all_new_notes):
                sys.stdout.write(f"\r  Progress: {i}/{len(all_new_notes)} ({i/len(all_new_notes)*100:.0f}%)")
                sys.stdout.flush()
        print(f"\n  Done: {len(all_new_notes) - errors} added, {errors} errors.")

    if UPDATES:
        print(f"\nRe-splitting {len(UPDATES)} existing subnotes...")
        upd_errors = 0
        for j, u in enumerate(UPDATES, 1):
            try:
                invoke('updateNoteFields', note={'id': u['id'], 'fields': u['fields']})
            except Exception as e:
                print(f"\n  Error updating '{u['noid']}': {e}")
                upd_errors += 1
            if j % 10 == 0 or j == len(UPDATES):
                sys.stdout.write(f"\r  Progress: {j}/{len(UPDATES)}")
                sys.stdout.flush()
        print(f"\n  Done: {len(UPDATES) - upd_errors} updated, {upd_errors} errors.")

    if DELETIONS:
        print(f"\nDeleting {len(DELETIONS)} merged-away subnotes...")
        try:
            invoke('deleteNotes', notes=[d['id'] for d in DELETIONS])
            print(f"  Done: {len(DELETIONS)} deleted.")
        except Exception as e:
            print(f"  Error deleting notes: {e}")

    if order_updates:
        print(f"\nUpdating order field for {len(order_updates)} existing notes...")
        for j, (note_id, new_order) in enumerate(order_updates.items(), 1):
            invoke('updateNoteFields', note={'id': note_id, 'fields': {'order': new_order}})
            if j % 20 == 0 or j == len(order_updates):
                sys.stdout.write(f"\r  Progress: {j}/{len(order_updates)}")
                sys.stdout.flush()
        print()

    print("Setting order on new notes...")
    target2_ids = invoke('findNotes', query=f'"deck:{TARGET_DECK}"')
    target2_info = invoke('notesInfo', notes=target2_ids)
    noid_to_id2 = {
        n['fields'].get('noID', {}).get('value', '').strip(): n['noteId']
        for n in target2_info
    }
    order_set_errors = 0
    for nn in all_new_notes:
        note_id2 = noid_to_id2.get(nn['noid'])
        if note_id2:
            try:
                invoke('updateNoteFields', note={
                    'id': note_id2,
                    'fields': {'order': nn['fields']['order']}
                })
            except Exception as e:
                print(f"  Error setting order for '{nn['noid']}': {e}")
                order_set_errors += 1
    if order_set_errors:
        print(f"  {order_set_errors} order-set errors.")

    print("\nAll done.")
    print("\a", end="", flush=True)

if __name__ == '__main__':
    main()
