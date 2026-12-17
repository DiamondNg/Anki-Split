# Full audit of both decks — 2026-12-17 (report only, no deck changes made)

Data read fresh from AnkiConnect (port 8766) after the user finished the audio.

## 1. Structure — OK
- Bhikkhunī Pātimokkha deck: 358 notes / 716 cards, none suspended.
- For Bhikkhunī deck: 547 notes / 1,094 cards, all suspended.
- One note type, 20 fields, no tags, no duplicate/empty noIDs, `order` contiguous in both decks.

## 2. Audio — OK
- Every `[sound:…]` reference resolves: Bhikkhunī Pātimokkha deck 716/716, For Bhikkhunī deck 1,094/1,094 (the 10 previously missing files are now in collection.media).
- Note: the collection.media copies are re-encoded (64 kbps, no LAME tag, ~20% smaller) versus the H: originals (128 kbps), so 1,119 files differ byte-wise between H: and media. Playback is unaffected. The `Bi_SK.mp3` restored to H: earlier today came from media, so it is the smaller re-encoded version, not the original 128 kbps file.
- 4 H: files are referenced by no note and are not in media: `ABi_PJ_3.1 (1).mp3`, `ABi_PJ_3.3 (1).mp3`, `ABi_PJ_6.1 (1).mp3`, `Bi_PKND.mp3`.

## 3. Errors found (need your decision)
1. **PC 155 Alternative English — stray PDF page-break text.** After `[77]` it continues with ` 73 Sikkhamānāya, bhikkhave, bhikkhuniyā aññātabbaṁ paripucchitabbaṁ paripañhitabbaṁ, ayaṁ tattha sāmīci.` (page number 73 + Pali from PC 149). In 6 notes: `PC 155`, `PC 147-156`, `PC` (both decks). Fix: delete that tail.
2. **For Bhikkhunī deck `SK 11-20` — 6 story fields empty** (`Story`, `Vibhaṅga`, `Non-offence`, `P.Story`, `P.Vibhaṅga`, `P.Non-offence`). The Bhikkhunī Pātimokkha deck's `SK 11-20` has them. This is the only clone that differs from its source (344 clones checked, all 17 content fields).
3. **For Bhikkhunī deck `SK 0-10` Alternative version is missing the opening line** `Ime kho panāyyāyo, sekhiyā dhammā uddesaṁ āgacchanti.` Its Pali, English and Alternative English all start with the opening line, and so does the whole-section `SK` Alternative version.
4. **Space before comma** `dosagāminiyo , na ca` in Pali + Alternative version of `SA 17` and `SA` (both decks) and For Bhikkhunī `SA 17.6` (10 field values, 5 notes).
5. **PJ 1–4 story fields are the Bhikkhu Vibhaṅga** (`pli-tv-bu-vb-pj1..4`, exact match). SuttaCentral has no Bhikkhunī story text for these rules (they are shared with the Bhikkhus). Is the Bhikkhu story OK there or should the fields be blank or labelled?

## 4. Story fields vs SuttaCentral (bilara `published` 2026-12-16) — mostly drift, not errors
Bhikkhunī Pātimokkha deck, 229 single-rule notes with story fields:
- About 92 notes have no Bhikkhunī Vibhaṅga file on SuttaCentral (SA 7–9, NP 13–30, PC 97–166, PJ 1–4: rules shared with Bhikkhus), so they can't be checked against a Bhikkhunī source.
- For the ~137 notes that can be checked:
  - Pali: `P.Non-offence` all exact; `P.Vibhaṅga` all but 3 exact (SA 8, SA 13, NP 12); `P.Story` 97 exact, ~33 small differences.
  - English: `Non-offence` 107 exact + 23 small differences; `Story` 83 exact + ~47 small differences; `Vibhaṅga` almost all differ slightly, mainly because the deck has the heading word "Definitions" that the current SuttaCentral text no longer has.
  - Typical English differences (deck → SuttaCentral now): "nuns dwelling place" → "nunnery", "pleasure house" → "gallery", "girls" → "women", "can" → "could", "'ll" → "will", "an adz" → "a machete". These look like SuttaCentral revisions since the fields were filled in, not copying mistakes.
- For Bhikkhunī deck SK rule notes (50): all 6 story fields filled; they are per-rule excerpts and were not compared word-for-word.

## 5. Checked and OK / not errors
- Range and whole-section notes rebuilt from their rules: Bhikkhunī Pātimokkha deck 106 checks, 0 problems. For Bhikkhunī deck: the only differences are the intended vagga headings (e.g. `parimaṇḍalavaggo paṭhamo`), Sekhiya group endings, conclusions, and the SK pair Alternative English being expanded (by design); plus item 3 above.
- Subnote joins: no new issues beyond the known overlap-review items.
- Santipada PDF vs Alternative fields: only PC 155 (above). NP 14 (PDF footnote digit) and SK pairs were false alarms.
- `ND 5` Alternative English starting "…up to the third time …. should any" is a deliberate lead-in (ND 4 has the rest).
- `&nbsp;` inside words in some Pali/Alt/Differences fields displays as a normal space — cosmetic only.
- Straight quotes in `Differences_from_Bhikkhu`, `AS 1-7` / `AS 3` Alt English ("accused's") and `Leader's invitation` — consistent house style.

## 6. Still open from earlier
- `reviews/english_overlap_review.md`: PJ 5 Eng/Alt, SA 2 Eng, SA 4 Eng/Alt, NP 25 Eng, PC 127 Eng, PC 138 Eng.
- `reviews/suttacentral_english_check.md`: conclusions wording, NP 30, PC 20, INTRO, FINAL 2 (not approved).
