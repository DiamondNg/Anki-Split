# -*- coding: utf-8 -*-
"""PC 54 Vibhaṅga: one approved wording update (bilara pli-tv-bi-vb-pc54). Usage: [--apply]"""
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import story_update as su
OLD = 'eating is seen, cooked food is seen, it is brought forward within arm’s reach, a refusal is seen.'
NEW = 'there is eating; there is cooked food; they stand within arm’s reach; there is an offering; there is a refusal.'
s, t = su.load(su.SRC), su.load(su.TGT)
segs, _ = su.pool_for('BI VIN PAT PC 54', s['BI VIN PAT PC 54'])
assert any(e.strip() == NEW for k, e, p in segs), 'new text not found in bilara'
plan = []
for deck, notes, k in (('source', s, 'BI VIN PAT PC 54'), ('target', t, 'BI VIN PAT BI PC 54')):
    v = notes[k]['Vibha\u1e45ga']; pars = v.split('<br><br>')
    assert pars.count(OLD) == 1
    plan.append((deck, k, notes[k]['id'], v, v.replace(OLD, NEW)))
    print(deck, k, 'ok')
if '--apply' in sys.argv:
    json.dump([{'deck': d, 'noID': k, 'id': i, 'field': 'Vibha\u1e45ga', 'old': o} for d, k, i, o, n in plan],
              open(os.path.join(su.ROOT, 'backups', 'pc54_line_before.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    for d, k, i, o, n in plan: su.inv('updateNoteFields', note={'id': i, 'fields': {'Vibha\u1e45ga': n}})
    s2, t2 = su.load(su.SRC), su.load(su.TGT)
    print('verify', s2['BI VIN PAT PC 54']['Vibha\u1e45ga'] == plan[0][4], t2['BI VIN PAT BI PC 54']['Vibha\u1e45ga'] == plan[1][4])
