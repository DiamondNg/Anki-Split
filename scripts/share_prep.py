# -*- coding: utf-8 -*-
"""Before AnkiWeb sharing (2026-12-18): For Bhikkhunī deck + subdecks -> preset 'Bhikkhuni P chanting'
(user-approved; was 'Totally not doing', 0 new/0 reviews per day). Also reports estimated shared size
(sum of referenced media) of the four decks.  Usage: python share_prep.py [--apply]"""
import json, os, re, sys, urllib.request, collections
sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEDIA = 'C:\\Users\\ngxin\\AppData\\Roaming\\Anki2\\Pa\u00f1\u00f1\u0101dhammika\\collection.media'
APPLY = '--apply' in sys.argv
def inv(action, **params):
    r = urllib.request.Request('http://127.0.0.1:8766', data=json.dumps({'action': action, 'version': 6, 'params': params}).encode())
    res = json.load(urllib.request.urlopen(r))
    if res.get('error'): raise RuntimeError(f'{action}: {res["error"]}')
    return res['result']
BI = 'Pali Bhikkhun\u012b Patimokkha Memorizing'
TGT = BI + ' for Bhikkhun\u012b'
DECKS = ['Dhammapada Memorization Deck', 'Pali Patimokkha Memorizing Simple', BI, TGT]
names = inv('deckNames')
want = inv('getDeckConfig', deck=BI)
print('target preset:', want['name'], want['id'])
for top in DECKS:
    subs = [n for n in names if n == top or n.startswith(top + '::')]
    cfgs = collections.Counter(inv('getDeckConfig', deck=n)['name'] for n in subs)
    nids = inv('findNotes', query=f'deck:"{top}"')
    size = 0; files = set()
    for i in range(0, len(nids), 200):
        for n in inv('notesInfo', notes=nids[i:i + 200]):
            for f in n['fields'].values():
                files.update(re.findall(r'\[sound:([^\]]+)\]', f['value']))
                files.update(re.findall(r'<img[^>]+src="([^"]+)"', f['value']))
    for fn in files:
        p = os.path.join(MEDIA, fn)
        if os.path.exists(p): size += os.path.getsize(p)
    print(f'{top}: {len(subs)} decks, presets {dict(cfgs)}, media {len(files)} files {size/1e6:.1f} MB')
subs = [n for n in names if n == TGT or n.startswith(TGT + '::')]
old = {n: inv('getDeckConfig', deck=n)['name'] for n in subs}
if APPLY and not os.path.exists(os.path.join(ROOT, 'backups', 'share_prep_presets_before.json')):
    json.dump(old, open(os.path.join(ROOT, 'backups', 'share_prep_presets_before.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('setDeckConfigId:', inv('setDeckConfigId', decks=subs, configId=want['id']))
    print('now:', collections.Counter(inv('getDeckConfig', deck=n)['name'] for n in subs))
