# -*- coding: utf-8 -*-
"""Back up the Bhikkhu Pātimokkha deck (Pali Patimokkha Memorizing Simple) before the story-field import.

Writes:
  backups/bu_deck_before_story.json      notes (all fields, tags, model) + cards (scheduling summary)
  backups/bu_model_pali_sentences.json   'Pali Sentences' templates + CSS + fields
  %USERPROFILE%/Documents/Anki-Split-backups/bu_deck_before_story.apkg   full .apkg with scheduling + media (not in git)
"""
import json, os, sys, urllib.request
sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DECK = 'Pali Patimokkha Memorizing Simple'

def inv(action, **params):
    r = urllib.request.Request('http://127.0.0.1:8766',
        data=json.dumps({'action': action, 'version': 6, 'params': params}).encode(),
        headers={'Content-Type': 'application/json'})
    res = json.load(urllib.request.urlopen(r))
    if res.get('error'): raise RuntimeError(res['error'])
    return res['result']

nids = inv('findNotes', query=f'deck:"{DECK}"')
notes = inv('notesInfo', notes=nids)
cids = inv('findCards', query=f'deck:"{DECK}"')
cards = inv('cardsInfo', cards=cids)
keep = ('cardId', 'note', 'ord', 'deckName', 'type', 'queue', 'due', 'interval', 'factor', 'reps', 'lapses', 'mod')
cards = [{k: c.get(k) for k in keep} for c in cards]
json.dump({'deck': DECK, 'notes': notes, 'cards': cards},
          open(os.path.join(ROOT, 'backups', 'bu_deck_before_story.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
m = 'Pali Sentences'
json.dump({'model': m, 'fields': inv('modelFieldNames', modelName=m),
           'templates': inv('modelTemplates', modelName=m), 'css': inv('modelStyling', modelName=m)['css']},
          open(os.path.join(ROOT, 'backups', 'bu_model_pali_sentences.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
outdir = os.path.join(os.path.expanduser('~'), 'Documents', 'Anki-Split-backups')
os.makedirs(outdir, exist_ok=True)
apkg = os.path.join(outdir, 'bu_deck_before_story.apkg')
print('export apkg:', inv('exportPackage', deck=DECK, path=apkg, includeSched=True), apkg,
      os.path.getsize(apkg) if os.path.exists(apkg) else 'missing')
print('notes', len(notes), 'cards', len(cards))
