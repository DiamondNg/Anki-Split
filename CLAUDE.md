# Anki-Split Memory

Last updated: 2026-12-17

## Environment
- Anki profile: `Paññādhammika`
- Collection media folder: `C:\Users\ngxin\AppData\Roaming\Anki2\Paññādhammika\collection.media`
- AnkiConnect endpoint: `http://127.0.0.1:8766` (note: port 8766, not the default 8765)
- Source audio: `H:\My Drive\Pātimokkha audio`
  - Alt Pali recordings: `Alt Pali - Bhikkhuni Patimokkha` (filename prefix `ABi_`)
  - Ayya Sudinna recordings: `Ayya Sudinna - Bhikkhuni Patimokkha` (filename prefix `Bi_`)

## Anki decks and note type
- Target decks (no deck is named exactly "Pali Bhikkhuni patimokkha"):
  - `Pali Bhikkhunī Patimokkha Memorizing` — 358 notes
  - `Pali Bhikkhunī Patimokkha Memorizing for Bhikkhunī` — 547 notes
- Note type: `Pali Sentences Bhikkhunī Pātimokkha`
- Audio fields:
  - `Audio_Sudinna` — references `Bi_*` files (Ayya Sudinna)
  - `Alternative Sound` — references `ABi_*` files (Alt Pali)
- Key text fields: `noID`, `Name of rule`, `Pali`, `Alternative version`, `Group`, `Vagga name`, `English`, `Alternative English`, etc.

## Audio import and fixes completed
- Dec 2026: Imported all MP3s from `H:\My Drive\Pātimokkha audio` into `collection.media` (1,115 MP3 files, 1,062 unique filenames). Non-MP3 files (e.g. `Renaming*.xlsx`) were not copied.
- Renamed 53 misnamed Alt Pali files in `Alt Pali - Bhikkhuni Patimokkha\06 Pacittiya` from `Bi_PC_*.mp3` to `ABi_PC_*.mp3`.
- Renamed 197 misnamed Ayya Sudinna files with suffixes `].mp3` or `]_.mp3` to clean `.mp3` filenames.
- Re-copied the renamed files plus all 246 Ayya Sudinna `Bi_PC_*.mp3` files into `collection.media`.
- Verified by MD5:
  - All 246 `Bi_PC_*` in media match Ayya Sudinna's recordings.
  - All 53 renamed `ABi_PC_*` match Alt Pali's recordings.
  - All 197 renamed Ayya Sudinna files match source.
- After fixes:
  - `Pali Bhikkhunī Patimokkha Memorizing`: 711/716 audio refs resolve; 5 missing.
  - `Pali Bhikkhunī Patimokkha Memorizing for Bhikkhunī`: 1,084/1,094 refs resolve; 10 missing.
- Remaining genuinely absent audio (not present in source under any name):
  - Alt Pali (missing in both decks): `ABi_AS-FINAL.mp3`, `ABi_PD_1.FULL.mp3`, `ABi_PJ.mp3`, `ABi_PJ_CONCL.mp3`, `ABi_PK-ND.mp3`
  - Ayya Sudinna combined Sekhiya ranges (missing only in the "for Bhikkhunī" deck): `Bi_SK_0_10.mp3`, `Bi_SK_1_2.mp3`, `Bi_SK_3_4.mp3`, `Bi_SK_5_6.mp3`, `Bi_SK_15_16.mp3`
- Collection media also has unrelated leftover/duplicate files: `ABi_PJ_3.1 (1).mp3`, `ABi_PJ_3.3 (1).mp3`, `ABi_PJ_6.1 (1).mp3`, `ABi_PD_1.mp3`, `Bi_PKND.mp3`.

## Templates
- Front template (Pali–English) saved at: `templates/front_pali_english.html` (synced to the final applied Pali-En Front; original is in `templates/original/`)
- Dumped template state saved under `templates/`:
  - `templates/original/` — original Anki templates before audio-switching edits.
  - `templates/raw/` and `templates/updated/` — final applied templates: combined JSON plus individual HTML for `Pali-En`/`En-Pali` `Front`/`Back`, and note-type CSS.
  - `templates/raw/deck_configs.json` — deck option backups.
- Final template behavior:
  - Physical toggle switches between `Modified Ayyā Sudinnā + Brahmāli` (Pali + `Audio_Sudinna`) and `Santipada` (`Alternative version` / fallback `Pali` + `Alternative Sound`).
  - Persists version in `localStorage` key `ankiRuleVersion` (default `sudinna`).
  - Text size selector persists in `localStorage` key `ankiMasterTextSize` (default `30px`) and sets CSS variable `--master-text-size`.
  - Both toggles use anti-jump logic (`no-transition` class removed after 100 ms) and keyboard up/down support for the size selector.
  - Autoplay-aware audio switching in all four card templates (`Pali-En` Front/Back, `En-Pali` Front/Back), applied to shared note type `Pali Sentences Bhikkhunī Pātimokkha`.
  - Toggle click when Anki autoplay is allowed stops prior audio and immediately plays the selected version via that block's replay icon/`pycmd('play:q:N')` (Pali-En) or `play:a:N` (En-Pali Back).
  - Autoplay allowed state is probed per render with a muted `new Audio(data:wav)` check; when Anki autoplay is off, toggle clicks do not auto-play (manual replay icon still works).
  - Initial render when autoplay allowed: Pali-En question auto-plays only the selected version; En-Pali answer auto-plays only the selected version; Pali-En answer initial reveal stays native-silent until toggle click; En-Pali question has no audio.
  - Both target deck configs currently have `autoplay: true`, `replayq: true` (`Bhikkhuni P chanting`, `Totally not doing`).

## Terminology and working rules (user's instructions, 2026-12-17)
- Call the decks **"Bhikkhunī Pātimokkha deck"** (= `Pali Bhikkhunī Patimokkha Memorizing`, the master; scripts call it SOURCE) and **"For Bhikkhunī deck"** (= `Pali Bhikkhunī Patimokkha Memorizing for Bhikkhunī`; scripts call it TARGET). Use these two names consistently with the user; don't say "live deck".
- Always read deck data directly via AnkiConnect. Don't rely on the Excel/CSV/txt exports or old .py files in the H: folder (mostly Aug–Sep 2026, outdated); check file dates if they're used at all.
- Santipada text = `Bhikkhuni-Patimokkha-Fourth-Edition_Pali-and-English-International-Edition-by-FoEBT-4-August-2019.pdf` in the H: folder (the "(2)" copy has identical text). Extract with `C:\texlive\2026\bin\windows\pdftotext.exe -enc UTF-8`. The `Alternative version` / `Alternative English` fields follow it; the `English` field follows SuttaCentral Brahmali `pli-tv-bi-pm`.
- SuttaCentral checks: English only, report only, run any change by the user first.
- Don't unsuspend anything. The user records the missing audio themselves.

## Deck structure / split project (reviewed 2026-12-17)
- Source repo files downloaded to `source_repo/` (from GitHub DiamondNg/Pali-TTS-for-Andriod): `BiPv7.xlsx`, `BiPv8.xlsx`, `update_bip.py`, its `CLAUDE.md`, both deck `.txt` exports; `live_decks_snapshot.json` = live AnkiConnect dump of both decks.
- Scripts + notes live in `H:\Other computers\My laptop\ngxin\Documents\Buddhist Stuffs\Bhikkhunī Pātimokkha` (older Mac copies from Sep 30): `clone_deck.py` (source→target, noID `BI VIN PAT X`→`BI VIN PAT BI X`), `split_deck.py` + `split_keys.py` (subnotes matching Bhikkhu "Pali Patimokkha Memorizing Simple" splits; Story/Vibhaṅga from bilara-data `pli-tv-bi-vb`), `sync_bhikkhuni.py` (source→target for 1:1 notes, not subnotes), `CONTEXT_JOB2_SPLIT_FIXES.md`, `SPLIT_REVIEW_*.md`. Scripts use AnkiConnect port 8765 (here it is 8766).
- Live: source 358 notes (all active); target 547 notes = 345 1:1 clones + 202 split subnotes; all 1,094 target cards suspended. 13 source range notes (SK ranges, AS 1-7) were not cloned 1:1, they were replaced by subnotes.
- GitHub exports = live (except source NP 15, where "taṁ" was removed on 2026-10-31 and not synced to target NP 15.x). H: exports are older and include SA 10.6 / SA 14.4, which are not in the live deck (no audio for them either).
- Subnote text check: Pali splits rejoin correctly for all 58 split rules. English overlap review (2026-12-17): remaining to review in NP 25, PC 127, PC 138, PJ 5, SA 2, SA 4; Alt English in PJ 5, SA 4, plus punctuation in PJ 6 (quote mark) and SA 10 (space). NOT a problem (checked 2026-12-17): empty `Alternative version` on a subnote just falls back to Pali on the card, and for PJ 5, PJ 6, SA 1, SA 11, PC 36 the subnotes join exactly to the parent's Alternative version. SA 11 detail: SA 11.1–11.3 are 1:1 clones of source subnotes (created 2026-08-06 in source), not splitter output; the Alternative version on SA 11 and SA 11.3 is a byte-for-byte copy of Pali (11.1/11.2 empty), so Santipada = PTS wording for this rule. Source has 8 notes whose Alt version is an exact copy of Pali (ND 5, ND 7, NP 15, SA 8, SA 11, SA 11.3, SA 14, SA 17); target has 103.
- bilara-data local `published` was at 8dbbd00 (2026-05-01), 1,739 commits behind; user is updating it themselves. Slow on Google Drive, so a fresh shallow clone was made at `C:\bilara-data` (branch `published`, commit 654114e5, 2026-12-16; `git clone --depth 1`, refresh by re-cloning). The old Drive copy was left half-pulled; don't run git status there.

- Done 2026-12-17: removed "taṁ" from "bhikkhuniyā taṁ paṭiggahetabbaṁ" in Pali of source NP 11-20 + NP (composites) and target NP 15, NP 15.2, NP 11-20, NP. Source NP 15 was already fixed by user. Backup of old values: `backups/np15_tam_before.json`. Source NP 15's Alt version never had it.
- Source→target updater = `sync_bhikkhuni.py` (copy in `scripts/`, port changed to 8766, also split_deck/split_keys/clone_deck in `scripts/` and `source_repo/update_bip.py`; originals in H: untouched). It syncs 1:1 clones only (not split subnotes) and its SK recompose step would rewrite Alternative English on 12 SK combined notes with whitespace-only changes — not pushed.

- Done 2026-12-17: Sekhiya group-ending phrases in Alt Pali (Santipada): `Chabbīsati-sāruppā` after SK 26, `Samatiṁsa-bhojana-paṭisaṁyuttā` after 56, `Soḷasa-dhammadesana-paṭisaṁyuttā` after 72, `Tayo pakiṇṇakā` after 75. Bhikkhunī Pātimokkha deck already had them (SK 21-26, 56-60, 71-75, SK). For Bhikkhunī deck was missing them in SK 26, 56, 72, 75, 21-30, 51-60, 61-75 → added (`<br><br>` + phrase after the rule; backup `backups/sk_endings_before.json`). Cause: `_parse_sk_alt` in `scripts/split_deck.py` dropped un-numbered segments; fixed (stores them as `ending`), and `scripts/sync_bhikkhuni.py` `recompose_sk` now appends them in individual/pair/range notes. Verified: re-running recompose shows no Alt-version differences left.
- Done 2026-12-17: SuttaCentral English corrections (user-approved) applied to the `English` field only; backup `backups/sc_english_before.json`. Rules: SA 7, SA 8, SA 9 (source rule notes + source `SA` composite + For Bhikkhunī deck clone/subnotes SA 8.2, 9.2 + `BI SA` composite; wording "...then that nun too has committed an immediate offense entailing sending away and suspension."), SA 11 + SA 11.1/11.2 ("has had a legal issue decided against her/you"), PJ 6/6.3 ("I will neither confront…"), PJ 8.3 ("for him for that purpose"), PK 4 + PK/PK-ND composites ("no one"). Source edits pushed directly, then `scripts/sync_bhikkhuni.py` propagated 16 direct-sync notes + 12 SK pair notes to For Bhikkhunī deck. Verified remaining sync diffs = 0.
- Done 2026-12-17: For Bhikkhunī deck pair notes SK 1 2 … SK 23 24 now have full Alternative English for both rules: rule 2 populated from the source's collapsed go/sit entry and rule 1 cleaned of the alternate markup (`lower robe {upper robe}` → `lower robe` / `upper robe`; `go {sit}` → `go` / `sit`) via `_pair_alt_eng_first` + `_pair_alt_eng_second` in `scripts/sync_bhikkhuni.py` `recompose_sk.pair` and `scripts/split_deck.py`. E.g. `3. {-being well covered} I will go well covered…<br><br>4. {-being well covered} I will sit well covered…`. Re-run sync shows 0 remaining SK diffs.
- Done 2026-12-17: removed PDF page-number/heading artefact "81 Sekhiyā Ime kho panāyyāyo, sekhiyā dhammā uddesaṁ āgacchanti." from source `SK 11-20` and `SK` Alternative English (propagated to target `BI SK 11-20`, `BI SK 15 16`, `BI SK`).
- Done 2026-12-17: PJ 6.2 Alternative English straight `'` after "sort," → curly `’`; SA 10 + `SA` composite Alternative English stray space "Sakyan- daughter" → "Sakyan-daughter" (both propagated to For Bhikkhunī deck). Backup `backups/punct_fixes_before.json`. SA 11 colons left unchanged per user.
- Reviews regenerated clean (no PowerShell encoding mojibake) with saved scripts `scripts/review_english_overlap.py` → `reviews/english_overlap_review.md` (today: 8 to review, 112 OK; PJ 6 Alt and SA 10 Alt now OK) and `scripts/review_suttacentral_english.py` → `reviews/suttacentral_english_check.md` (today: 313 checked, 302 identical, 10 differences + INTRO not found; remaining are conclusions, NP 30, PC 20, INTRO, FINAL 2).
- SA 11 vs Santipada PDF: identical words; deck adds two colons ("vadeyya:", "vacanīyā:") not in the PDF. User said leave unchanged.

## Full all-field audit of both decks (in progress 2026-12-17, report only, nothing changed yet)
- Structure OK: 358/547 notes, 20 fields, 2 cards/note, no duplicate/empty noIDs, order contiguous, no tags; target all suspended.
- Clone parity: 345 target clones byte-identical to source in every field EXCEPT `BI SK 11-20`: `Story`, `Vibhaṅga`, `Non-offence`, `P.Story`, `P.Vibhaṅga`, `P.Non-offence` are empty in target but populated in source. Not fixed.
- Subnote joins: 228 checks, no new issues beyond known overlap-review items.
- Audio refs: unchanged (source 5 missing Alt; target 10 missing), as listed above.
- Santipada PDF vs Alt fields (single-rule notes): only real error = **PC 155 Alt English** has stray PDF page-break text appended after `[77]`: ` 73 Sikkhamānāya, bhikkhave, bhikkhuniyā aññātabbaṁ paripucchitabbaṁ paripañhitabbaṁ, ayaṁ tattha sāmīci.` Same in source `PC 147-156`, `PC` and target `BI PC 155`, `BI PC 147-156`, `BI PC` (6 notes). Not fixed, awaiting approval. False alarms: NP 14 (PDF footnote digit), SK pair notes (comparison artefact).
- Anomaly scan: minor only. Space before comma `dosagāminiyo , na` in source `SA` (AltV + Pali) and target `BI SA 17.6`; `&nbsp;` in PC 36 Pali and in several Alt fields; straight quotes in `AS 1-7` Alt English and `Leader's invitation` (intended).
- Story fields vs current bilara (229 source single-rule notes): PJ 1–4 story fields are the **Bhikkhu** text (`pli-tv-bu-vb-pj1..4`, exact match), because bilara `pli-tv-bi-vb-pj1..4` has no story text; user to decide. bilara has no bhikkhunī vibhaṅga files for SA 7–9, NP 13–30, PC 97–166 (PC 91–93 is one combined file); confirmed on GitHub `published`, so those can't be checked against bi-vb (74 notes per field unverifiable). Pali fields mostly exact (P.Non-offence 137, P.Vibhaṅga 133, P.Story 102 exact). English fields mostly small wording drift from an older bilara snapshot (deck has extra "definitions" heading words in ~130 Vibhaṅga; "nuns dwelling place"→"nunnery", "pleasure house"→"gallery", "girls"→"women", "can"→"could", "'ll"→"will", etc.). Outputs: `%TEMP%\opencode\story_audit_source*.txt`, script `audit_story_source.py`.
- DONE: full report delivered as `reviews/full_audit_2026-12-17.md` (fresh AnkiConnect dump). Additional findings: For Bhikkhunī `SK 0-10` Alternative version lacks the opening "Ime kho panāyyāyo, sekhiyā dhammā uddesaṁ āgacchanti." (its other text fields have it); `dosagāminiyo ,` space also in `SA 17` (both decks). Composite rebuild check: source 106 checks, 0 issues. Awaiting user decisions on items 1–5 in the report; nothing changed.
- Done 2026-12-18 (user-approved, `scripts/fix_audit_items.py`, backup `backups/audit_fixes_before.json`, 23 fields, verified): PC 155/147-156/PC Alt English page-break tail removed (both decks); For Bhikkhunī `SK 11-20` 6 story fields copied from source; For Bhikkhunī `SK 0-10` Alt version now starts with the Sekhiya opening line; `dosagāminiyo ,` → `dosagāminiyo,` (SA 17, SA, BI SA 17.6).
- User 2026-12-18: story fields of rules shared with Bhikkhus intentionally use the Bhikkhu Vibhaṅga; `Bhikkhu_rule_match` ("Matches Bu PC 37", "Bhikkhu Pācittiya 39") says which bu rule. PJ 1–4 Bhikkhu text is correct. English overlap review: all good (closed).
- Done 2026-12-18: English story fields (Story/Vibhaṅga/Non-offence) updated to current `C:\bilara-data` with `scripts/story_update.py --apply` (paragraph-aligned; keeps deck layout; skips paragraphs SuttaCentral re-split/renumbered, e.g. PJ 5 permutations, SA 7 matchmaker permutations — 140 paragraphs left, listed in `reviews/story_update_preview.md`). 700 fields (357 source + 343 For Bhikkhunī clones), 977 paragraphs; list `reviews/story_update_applied.md`; backup `backups/story_english_before.json`. Re-run shows 0 pending; clone parity 344/344. Pali story fields NOT changed: wording differs only in SA 7 (straight quotes/hyphens, merged lines, older edition) and NP 20 P.Non-offence ("niṭṭhitaṁ" vs "niṭṭhitaṁ dasamaṁ"); missing Pali lines FILLED 2026-12-18 (user-approved) with `scripts/pali_fill.py` (inserts bilara segments only inside clean gaps between two exactly matching adjacent deck lines, no headings in the gap; pass 1 max gap 6, pass 2 `--maxgap=60` added SA 14, SA 17, NP 15 runs): 60 fields / 212 lines per deck, same in For Bhikkhunī clones; list `reviews/pali_fill_applied.md`; backups `backups/pali_fill_before_pass1.json`, `_pass2.json`; clone parity 344/344. Still not filled (by design): headings (Namo tassa…, Vinītavatthu), chapter-end summaries (SA 13, SA 17 P.Non-offence, NP 12, PC 96), SA 7 (older edition, restructured), PJ 5 permutations, NP 14 (4 lines, not a clean gap), PC 1/PC 98 Jātaka and PC 110 second sub-story (deck keeps them in a different field), NP 20 "dasamaṁ". Pali wording of SA 7 / NP 20 left for user. `scripts/story_refresh.py` = earlier whole-field regenerator (not used for writing).
- User 2026-12-18: the remaining SuttaCentral English differences (conclusions, NP 30, PC 20, FINAL 2, INTRO), SA 7 old-edition question and NP 20 "dasamaṁ" — leave as they are (closed).
- User rule 2026-12-18: keep the deck's "The training rule on X, the nth, is finished." / subchapter "… is finished." lines (closer to the Pali); never update them from SuttaCentral. `story_update.py` now skips them.
- Done 2026-12-18 with `scripts/story_fix2.py --apply` (backup `backups/story_fix2_before.json`, 168 fields, verified; list `reviews/story_fix2_applied.md`): (1) reverted 62 "… is finished." lines (×2 decks) that story_update had changed; (2) 18 one-line English updates (SA 9, SA 12, SA 15, SA 17, PC 54 non-offence, PC 63, 66, 67, 72, PC 127, PC 146); (3) sub-stories must be in Story fields — checked all rules: only PC 110 had its second sub-story in Vibhaṅga/P.Vibhaṅga → moved into Story/P.Story (heading dropped); (4) PJ 5 and SA 7 six story fields rebuilt from bilara in deck layout (PJ 5: only English Vibhaṅga changed — new numbered permutations "(1) If he…"; SA 7: SuttaCentral line breaks/punctuation, Vibhaṅga 261→655 paras, P.Vibhaṅga 215→608, P.Story 45→157, Non-offence 1→9; own "is finished" lines unchanged); (5) NP 14 P.Vibhaṅga +4 pāsāda/hammiya lines. Plus `scripts/fix_pc54_line.py` (PC 54 Vibhaṅga "there is eating; …", backup `backups/pc54_line_before.json`). Re-runs: story_update 0 pending (85 "is finished" lines kept by rule; Pali diff only NP 20 dasamaṁ), pali_fill 0, story_fix2 0; clone parity 344/344.
- Final recheck 2026-12-18 (fresh dump): no errors. Structure/cards/suspension OK; audio 716/716 + 1,094/1,094; HTML tags balanced; no mojibake/PDF artefacts/empty paragraphs; story fields all-6-or-none with Eng/Pali paired; clone parity 344/344; composites source 106/0 flagged, target only intended differences; PDF Alt check only NP 14 footnote + SK pair false alarms; SC English = the 11 closed items; story/Pali refresh scripts 0 pending. Cosmetic only: 36 story fields with double spaces copied from bilara (invisible on cards), NP 4 Story has `<i lang='pi'>` with single quotes (renders the same).
- Done 2026-12-18 Sekhiya (`scripts/sk_fix.py --apply`, backup `backups/sk_fix_before.json`, 160 fields, verified):
  - Alt English of grouped notes expanded like the pair notes (no more "lower robe {upper robe}" / "go {sit}"; each go/sit pair now two numbered entries): source SK 1-10, 11-20, 21-26, SK; then `sync_bhikkhuni.py` pushed For Bhikkhunī SK 0-10, 11-20, 21-30, SK (backup `backups/sk_alteng_sync_before.json`). Pair builder already prefers the even rule's own entry, so pairs unchanged.
  - Story/Vibhaṅga/Non-offence (+ P.*) of grouped notes: each rule's `<hr>`-separated block starts with its number ("1. …"): source 13 SK range notes + For Bhikkhunī SK 11-20.
  - For Bhikkhunī pair notes SK 1 2 … SK 23 24 had story fields for the first rule only → second rule's block added (generator `split_deck.get_bilara_for_sk`, which reproduces all existing For Bhikkhunī SK story fields exactly), `<hr>`-separated, both numbered. Check: 156/156 fields numbered correctly (26 notes × 6).
  - For Bhikkhunī SK 26, 56, 72, 75 Alt English now end with the Santipada group line ("Part One: The 26 Dealing with Proper Behavior", "Part Two: The 30 Dealing with Food", "Part Three: The 16 Dealing with Teaching Dhamma", "Part Four: The 3 Miscellaneous Rules"); backup `backups/sk_alteng_endings_before.json`.
  - `sync_bhikkhuni.py` fixes: SK 0-10 Alt version keeps the opening line (falls back to SK 0 Pali); `_sk_endings` keeps Alt English group lines for individual/pair notes. `story_update.py`, `pali_fill.py`, `story_fix2.py` ignore the "N. " rule numbers (`su.PREF`). Sync dry-run: up to date; all story scripts 0 pending; clone parity 344/344; no SK grouped note misses a rule number in Pali/AltV/English/AltEng.
  - For Bhikkhunī SK range notes carry NO story fields (stories live on the pair/individual notes). User 2026-12-18: SK 11-20 having them was an earlier AI's mistake → its 6 story fields emptied (`scripts/clear_bi_sk11_20_story.py`, backup `backups/bi_sk11_20_story_before.json`). Expected clone-parity exception from now on: `BI SK 11-20` story fields empty vs source `SK 11-20` (all other 343 clones identical). The SK 11-20 story-copy steps in `fix_audit_items.py` / `sk_fix.py` are withdrawn.
- Audio (after the user's recordings, 2026-12-17): all refs resolve (716/716, 1,094/1,094). collection.media copies are re-encoded 64 kbps (H: originals 128 kbps), so 1,119 files differ byte-wise; restored H: `Bi_SK.mp3` is the media (re-encoded) version.

## Bhikkhu Pātimokkha deck (done 2026-12-18)
- Anki deck `Pali Patimokkha Memorizing Simple` (= AnkiWeb "Pali Bhikkhu Patimokkha Memorizing", shared/info/782910208): 523 notes, 1,046 cards (all but 1 in review), noIDs `VIN PAT …`, `VIN PK …`, `PPC…` (post-chants). Call it "Bhikkhu Pātimokkha deck".
- Its old note type `Pali Sentences` is SHARED (SBS chanting book, SBS Daily Chanting Sentences, Vinaya exam notes; 886 notes remain) — never edit it for this deck.
- User-approved: new note type `Pali Sentences Bhikkhu Pātimokkha` (old 9 fields + Story, Vibhaṅga, Non-offence, P.Story, P.Vibhaṅga, P.Non-offence); Bhikkhunī card design without toggle/Bhikkhu-correlation box (`templates/bhikkhu/`, back sides get `_supplementary.html` at `<!--SUPPLEMENTARY-->`); native audio (`A. Pali` on Pali-En Q / En-Pali A).
- `scripts/bu_story_import.py --apply`: 208 notes / 220 rules got stories from `C:\bilara-data` pli-tv-bu-vb (whole-rule notes PA/SA/AN/NP/PC/PD/SK n; SK pairs "1. …"<hr>"2. …"; no stories on sub-notes, composites, AS — bilara as1-7 has only rule text). Layout = Bhikkhunī: headers in <b>, Jātaka in Story, leading chapter-title headers dropped, stop after the rule's own "… is finished." line (chapter-end summaries cut), SK final ruling + explanation → Vibhaṅga, attribute quotes → double. Bilara "is finished" wording kept (Bhikkhu ordinals). Note type switched with AnkiConnect `updateNoteModel` (tested on throw-away note first): cards/scheduling/revlog unchanged (verified vs backup), 9 original fields unchanged.
- Backups: `backups/bu_deck_before_story.json`, `backups/bu_model_pali_sentences.json`, full apkg `C:\Users\ngxin\Documents\Anki-Split-backups\bu_deck_before_story.apkg` (not in git). Preview `reviews/bu_story_import_preview.md`.
- Cross-check vs Bhikkhunī deck shared-rule stories: 94–99 exact per field; differences only "is finished" wording, missing PJ sub-headings in Bhikkhunī deck, SA 8 verse line (older translation), Pali vagga-end summaries.
- Cosmetic: one noID is wrapped in nested `<div>`s (`VIN PAT PC 71.2`) — not changed.
- User must re-share the deck on AnkiWeb; sync may ask for full upload.

## Templates + AnkiWeb publishing (done 2026-12-18)
- `scripts/size_menu_fix.py` (backup `backups/size_menu_fix_before.json`): slim native text-size menu on Bhikkhunī + Bhikkhu note types (heavy `#textSizeSelect` CSS removed); Dhammapada note type `Pali Sentences Dhp` (only used by `Dhammapada Memorization Deck`): size menu centred above text (was right side), text full width. Copies in `templates/dhammapada/`.
- `scripts/share_prep.py`: For Bhikkhunī deck + 35 subdecks preset 'Totally not doing'/'Default' -> 'Bhikkhuni P chanting' (backup `backups/share_prep_presets_before.json`).
- AnkiWeb (user's Edge, logged in; share form = Title ≤60, Tags ≤60 chars, Support Page, Description (markdown + HTML OK, ≤65000), copyright checkbox; limit 20 shares/7 days; re-share from the same deck name updates the listing; share one at a time, wait for "Completed successfully"). Published 2026-12-18, all with Support Page https://github.com/DiamondNg/Anki-Split:
  - Dhammapada https://ankiweb.net/shared/info/729058415 (prepended "Updated 18th Dec 2026…" + support line; size 129.61 → 86.48 MB).
  - Bhikkhu https://ankiweb.net/shared/info/782910208 ("Major change planned…" paragraph replaced by "Updated 18th Dec 2026…" + support line; old "Anyone has Bhikkhunī's version of audio…" paragraph still there).
  - Bhikkhunī Pātimokkha deck https://ankiweb.net/shared/info/427938111 (new).
  - For Bhikkhunī deck https://ankiweb.net/shared/info/943428416 (new; companion link to 427938111).
  - Texts: `reviews/ankiweb_share_texts.json`.
  - Re-shared 2026-12-18 (user request; 10/20 weekly shares used): Bhikkhu — "Audio work is almost completed. Version 12th Aug 2026 …" paragraph removed (so "Updated 18th Dec 2026" is first), "Anyone has Bhikkhunī's version of audio…" replaced by links to 427938111 + 943428416; Bhikkhunī — companion line links 943428416; For Bhikkhunī — added "Prefer each rule as one whole card…? See the companion deck <a 427938111>" after the opening paragraph (bottom companion link kept). Verified on public pages.
  - CORRECTION 2026-12-18 (user): Bhikkhunī Pātimokkha deck is NOT "rules kept whole" — it is for those who already memorized the Bhikkhu Pātimokkha: 104 rules shared with bhikkhus ("Matches Bu …" in `Bhikkhu_rule_match`) kept whole; the 21 long rules unique to bhikkhunīs (PJ 5–8, SA 1–4/6/10–13, NP 3, PC 14/23/36/45/60/77, PD 1) split (parent whole note kept too). For Bhikkhunī deck = learning without the Bhikkhu Pātimokkha first: same 21 + 37 shared rules split (58). Both AnkiWeb descriptions + README corrected and re-shared (12/20 weekly shares used).

## Audio file restore (2026-12-17)
- User accidentally overwrote `Bi_SK.mp3` in `H:\My Drive\Pātimokkha audio\Ayya Sudinna - Bhikkhuni Patimokkha\08 Sekhiya - Ayya Sudinna` (folder then had a new `Bi_SK_1_2.mp3`, 59,547 bytes, 10:19 PM). Restored `Bi_SK.mp3` from collection.media (2,793,901 bytes, MD5 1F97B5EFCB165C539EA243592B55F9BA, verified). `Bi_SK_1_2.mp3` left untouched.

## Open items
- Test deck-options preset `__AnkiSplit Probe Test config` is gone (verified 2026-12-17).
- User approved removing SA 10.6 / SA 14.4 (already absent from For Bhikkhunī deck).
- English overlaps: user said all good (2026-12-18), closed.
- CLOSED (user: no change): remaining SuttaCentral `English` differences (`reviews/suttacentral_english_check.md`): section-end lines of ND/PJ/SA/NP/PC/PD/SK CONCL ("The recitation of … is the first" vs SC "The introduction is finished" etc.), SA CONCL "at fault"→"blameworthy", NP 30 "third subchapter on gold and silver" vs SC "…on almsbowls is finished", PC 20 "second subchapter on darkness" vs "…on the dark of the night is finished", FINAL 2 extra "Excellent! ×3", INTRO homage wording + [3x]. Also: add missing Pali story lines?
- No unsuspending. Audio: user records.
- Pair notes SK 1 2 … SK 23 24: Alternative English fully populated both rules (done); leading rule-name `{...}` markers kept.
