import json
import urllib.request
import sys

SOURCE_DECK = "Pali Bhikkhunī Patimokkha Memorizing"
TARGET_DECK = "Pali Bhikkhunī Patimokkha Memorizing for Bhikkhunī"
NOTE_TYPE   = "Pali Bhikkhunī Patimokkha Memorizing"

def invoke(action, **params):
    requestJson = json.dumps({'action': action, 'params': params, 'version': 6}).encode('utf-8')
    try:
        response = json.loads(urllib.request.urlopen(
            urllib.request.Request('http://127.0.0.1:8766', requestJson)
        ).read())
    except urllib.error.URLError:
        raise Exception("Cannot connect to AnkiConnect. Make sure Anki is open.")
    if len(response) != 2:
        raise Exception('Unexpected response format')
    if response.get('error'):
        raise Exception(response['error'])
    return response['result']

def transform_noid(noid):
    """BI VIN PAT X → BI VIN PAT BI X;  BI VIN X → BI VIN BI X"""
    if noid.startswith("BI VIN PAT "):
        return "BI VIN PAT BI " + noid[len("BI VIN PAT "):]
    if noid.startswith("BI VIN "):
        return "BI VIN BI " + noid[len("BI VIN "):]
    return noid

def transform_deck(deck_name):
    """Swap the source deck prefix for the target deck prefix, preserving subdecks."""
    if deck_name == SOURCE_DECK:
        return TARGET_DECK
    if deck_name.startswith(SOURCE_DECK + "::"):
        return TARGET_DECK + deck_name[len(SOURCE_DECK):]
    return TARGET_DECK

def clone():
    print(f"Source: {SOURCE_DECK}")
    print(f"Target: {TARGET_DECK}\n")

    # Fetch source notes
    print("Fetching source notes...")
    source_ids = invoke('findNotes', query=f'"deck:{SOURCE_DECK}"')
    if not source_ids:
        print("No notes found in source deck.")
        return
    source_notes = invoke('notesInfo', notes=source_ids)
    print(f"  {len(source_notes)} notes found in source.")

    # notesInfo doesn't include deckName — resolve it via cardsInfo
    print("Resolving deck names...")
    all_card_ids = [cid for note in source_notes for cid in note.get('cards', [])]
    cards_info = invoke('cardsInfo', cards=all_card_ids)
    card_to_deck = {c['cardId']: c['deckName'] for c in cards_info}
    note_to_deck = {}
    for note in source_notes:
        cards = note.get('cards', [])
        note_to_deck[note['noteId']] = card_to_deck.get(cards[0], SOURCE_DECK) if cards else SOURCE_DECK

    # Read model name from source rather than hardcoding it
    actual_model = source_notes[0].get('modelName', NOTE_TYPE)
    print(f"  Note type: {actual_model}")

    # Fetch existing noIDs in target (for idempotency)
    target_ids = invoke('findNotes', query=f'"deck:{TARGET_DECK}"')
    existing_noids = set()
    if target_ids:
        target_notes = invoke('notesInfo', notes=target_ids)
        for note in target_notes:
            noid = note['fields'].get('noID', {}).get('value', '').strip()
            if noid:
                existing_noids.add(noid)
        print(f"  {len(existing_noids)} notes already exist in target (will be skipped).\n")

    # Plan
    to_create = []
    skipped = 0
    for note in source_notes:
        fields = note['fields']
        noid = fields.get('noID', {}).get('value', '').strip()
        new_noid = transform_noid(noid)

        if new_noid in existing_noids:
            skipped += 1
            continue

        new_deck = transform_deck(note_to_deck.get(note['noteId'], SOURCE_DECK))

        new_fields = {name: data['value'] for name, data in fields.items()}
        new_fields['noID'] = new_noid

        to_create.append({
            'noid':   new_noid,
            'deck':   new_deck,
            'fields': new_fields,
            'tags':   note.get('tags', []),
        })

    if not to_create:
        print(f"Nothing to do — all {skipped} note(s) already exist in target.")
        return

    print(f"Ready to create {len(to_create)} note(s)  ({skipped} already exist, skipping).\n")
    print("Sample (first 8):")
    for n in to_create[:8]:
        print(f"  [{n['deck']}]  {n['noid']}")
    if len(to_create) > 8:
        print(f"  ... and {len(to_create) - 8} more")

    confirm = input("\nProceed? (y/n): ")
    if confirm.lower() != 'y':
        print("Aborted.")
        return

    # Create all target decks before adding notes
    unique_decks = sorted(set(n['deck'] for n in to_create))
    print(f"\nCreating {len(unique_decks)} deck(s)...")
    for deck in unique_decks:
        invoke('createDeck', deck=deck)

    errors = 0
    total = len(to_create)
    for i, n in enumerate(to_create, 1):
        try:
            invoke('addNote', note={
                'deckName':  n['deck'],
                'modelName': actual_model,
                'fields':    n['fields'],
                'tags':      n['tags'],
            })
        except Exception as e:
            print(f"\n  Error on '{n['noid']}': {e}")
            errors += 1
        sys.stdout.write(f"\rProgress: {i}/{total} ({i/total*100:.1f}%)")
        sys.stdout.flush()

    print(f"\n\nDone.  Created: {total - errors}  |  Errors: {errors}")
    print("\a", end="", flush=True)

if __name__ == "__main__":
    clone()
