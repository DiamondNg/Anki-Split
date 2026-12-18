# -*- coding: utf-8 -*-
"""For Bhikkhunī deck: empty the 6 story fields of BI SK 11-20 (user 2026-12-18: like the other
For Bhikkhunī SK range notes, it should have none; the stories live on the pair/individual notes).
Usage: [--apply]"""
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import story_update as su
F6 = ['Story', 'Vibha\u1e45ga', 'Non-offence', 'P.Story', 'P.Vibha\u1e45ga', 'P.Non-offence']
K = 'BI VIN PAT BI SK 11-20'
t = su.load(su.TGT)
n = t[K]
print({f: len(n[f]) for f in F6})
if '--apply' in sys.argv:
    json.dump([{'deck': 'target', 'noID': K, 'id': n['id'], 'field': f, 'old': n[f]} for f in F6 if n[f]],
              open(os.path.join(su.ROOT, 'backups', 'bi_sk11_20_story_before.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    su.inv('updateNoteFields', note={'id': n['id'], 'fields': {f: '' for f in F6}})
    t2 = su.load(su.TGT)
    print('after:', {f: len(t2[K][f]) for f in F6})
