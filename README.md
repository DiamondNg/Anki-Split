# Anki Split — Pali memorization decks (Pātimokkha & Dhammapada)

This repository is the support page for four Anki shared decks:

- **[Pali Dhammapada Memorization Deck](https://ankiweb.net/shared/info/729058415)** (`Dhammapada Memorization Deck` in Anki) — all 423 Dhammapada verses in Pali with audio, nine English translations and a Chinese translation to choose from, word breakdown, picture, summary and story.
- **[Pali Bhikkhu Patimokkha Memorizing](https://ankiweb.net/shared/info/782910208)** (`Pali Patimokkha Memorizing Simple` in Anki) — the Bhikkhu Pātimokkha for memorization, long rules split into smaller chunks. Every whole-rule card now also carries the origin story, analysis (Vibhaṅga) and non-offence clauses in Pali and English.
- **[Pali Bhikkhunī Patimokkha Memorizing](https://ankiweb.net/shared/info/427938111)** — the complete Bhikkhunī Pātimokkha, with origin stories, analysis (Vibhaṅga) and non-offence clauses, for those who have already memorized the Bhikkhu Pātimokkha: the 104 rules shared with bhikkhus are kept whole; the 21 long rules unique to bhikkhunīs are split into smaller sub-notes.
- **[Pali Bhikkhunī Patimokkha Memorizing for Bhikkhunī](https://ankiweb.net/shared/info/943428416)** — for those learning the Bhikkhunī Pātimokkha without having memorized the Bhikkhu Pātimokkha first: every long rule, including 37 shared with bhikkhus, is split into sentence-sized sub-notes (58 rules split); all cards start suspended.

The three Pātimokkha decks have Pali and English, Pali audio, a text-size selector, and collapsible **Origin Story / Vibhaṅga / Non-offence** sections with a **Pali only / Both / English only** view switch. The two Bhikkhunī decks also have two editions on every card (**Modified Ayyā Sudinnā + Brahmāli (based on PTS)** and **Santipada**), switched with a toggle; the Bhikkhu deck has one version.

## Found an error or problem? Please report it

If something on a card is wrong — a typo, missing or duplicated text, a wrong translation, an audio problem, a display/layout problem, or an error message — please open an issue so it can be checked and fixed:

**➡️ [Open a new issue](https://github.com/DiamondNg/Anki-Split/issues/new)**

You will need a free GitHub account. Before reporting, please make sure you are using the latest version of the deck from AnkiWeb.

### What to include in the issue

The more of these details you can give, the easier it is to find and fix the problem:

1. **Which deck** — `Pali Dhammapada Memorization Deck`, `Pali Bhikkhu Patimokkha Memorizing`, `Pali Bhikkhunī Patimokkha Memorizing` or `Pali Bhikkhunī Patimokkha Memorizing for Bhikkhunī`.
2. **Which card / note** — the **`noID`** shown at the top of the card (for example `dhp24:344` in the Dhammapada deck, `VIN PAT PC 5` in the Bhikkhu deck, `BI VIN PAT PC 155` or `BI VIN PAT BI PC 155` in the Bhikkhunī decks), and the verse / rule name and number if shown.
3. **Which side** — Pali → English or English → Pali.
4. **Which part of the card** — the verse / rule text itself, or a supplementary section (Dhammapada: translation, word breakdown, picture, summary, story; Pātimokkha: Origin Story / Vibhaṅga / Non-offence, and whether in the Pali or the English column).
5. **Which version** — Dhammapada: the translator selected in the menu (e.g. Bhikkhu Ṭhānissaro, Bhikkhu Sujato, 中文) and whether the *Alternative Version* was shown; Bhikkhunī decks: the edition selected with the toggle, **Modified Ayyā Sudinnā + Brahmāli (based on PTS)** or **Santipada**.
6. **What is wrong** — quote the exact text if you can, and say what you expected instead. For audio problems, say which rule/audio it is and whether the audio is missing, wrong, or does not play (and whether it happens on autoplay, when clicking replay, or when switching edition).
7. **Anki version and device** — desktop (Windows/macOS/Linux), AnkiMobile or AnkiDroid, and the Anki version number.
8. **Screenshots** — if possible, drag and drop a screenshot of the card into the issue. If an error message or popup appears, please include its full text.
9. **One issue per problem** — separate problems are easier to track separately.

Please do not include personal or private information, and do not upload your whole Anki collection or audio files. For checking a card, you can use **Browse → Preview** in Anki and include a screenshot of that.

## Bhikkhu deck: story fields (December 2026)

- New note type **`Pali Sentences Bhikkhu Pātimokkha`** = the original `Pali Sentences` fields (`noID`, `Group`, `S. Pali`, `NNote`, `S. English`, `A. Pali`, `A. English`, `Abbreviations`, `IsParagraph`) + `Story`, `Vibhaṅga`, `Non-offence`, `P.Story`, `P.Vibhaṅga`, `P.Non-offence`. The deck's notes were moved to it with their cards and review history unchanged; `Pali Sentences` itself (still used by the SBS chanting decks) was not touched.
- Card design follows the Bhikkhunī decks (`templates/bhikkhu/`), without the edition toggle.
- Story fields come from [bilara-data](https://github.com/suttacentral/bilara-data) (`pli-tv-bu-vb`, Bhikkhu Brahmali's English + the Pali root text), in the same layout as the Bhikkhunī decks. Only whole-rule notes have them (`VIN PAT PA 1`, `VIN PAT SA 5`, `VIN PAT AN 1`, `VIN PAT NP 10`, `VIN PAT PC 5`, `VIN PAT PD 1`, `VIN PAT SK 25` …); Sekhiya pair notes (`VIN PAT SK 1 2` …) carry both rules, numbered and separated by a line. Sentence sub-notes (`VIN PAT PA 1.1`), vagga/section composites and the Adhikaraṇasamatha notes have none.
- Scripts: `scripts/bu_backup.py` (backup), `scripts/bu_story_import.py` (dry run / `--apply` / `--test`). Report: `reviews/bu_story_import_preview.md`.

## Repository contents

| Folder / file | What it is |
| --- | --- |
| `templates/` | Anki note type card templates (HTML), styling (CSS) and deck-option snapshots; `templates/bhikkhu/` = Bhikkhu deck, `templates/dhammapada/` = Dhammapada deck |
| `scripts/` | Helper scripts used to build, check and sync the deck data |
| `reviews/` | Review and audit reports for the deck contents |
| `backups/` | JSON backups of fields before corrections were applied |
| `source_repo/` | Archived reference exports and upstream files from the original deck-split project |
| `CLAUDE.md`, `memory.md` | Working notes and change history for the project |

## Sources and credits

- **Dhammapada deck:** Pali verses with audio; English translations by Bhikkhu Ṭhānissaro, Bhikkhu Sujato, Bhikkhu Suddhāso, Bhikkhu Ānandajoti, Ācāriya Buddharakkhita, Nārada Mahāthera, Peter Feldmeier and Weragoda Sarada Mahāthera; Chinese translation by Bhikkhu Zhi Yun; full credits on the deck's AnkiWeb page.

- **Bhikkhu deck rule text:** Ñāṇatusita's *Bhikkhupātimokkha* ([text](https://github.com/sasanarakkha/nanatusita-patimokkha/releases)); English mostly from [*The Bhikkhu Pātimokkha: a word-by-word translation* by Bhikkhu Ñāṇatusita](https://bps.lk/olib/bp/bp627s_Nyanatusita_Bhikkhu-Patimokkha-Translation.pdf); audio by Bhante Ariyadhammika Mahāthera; built on earlier work by monks at Sasanarakkha Buddhist Sanctuary (SBS).
- **Bhikkhunī decks Pali:** Chaṭṭha Saṅgāyana edition (via SuttaCentral).
- **Story, analysis and non-offence (all decks):** Pali root text and Bhikkhu Brahmali's English translation from SuttaCentral / bilara-data (Bhikkhu Vibhaṅga where a Bhikkhunī rule is shared with bhikkhus).
- **Santipada edition:** *Bhikkhunī Pātimokkha, Fourth Edition* (2019), published by Santipada and printed by Friends of Early Buddhist Teachings (FoEBT); Pali text with English based on the translation by Ṭhānissaro Bhikkhu; edited by Sujato Bhikkhu, Tapassi Bhikkhu, Adhimuttā Bhikkhunī, Jāgariyā Sāmaṇerī, Tathālokā Bhikkhunī and Nimmalā Bhikkhunī.
- **Bhikkhunī decks audio:** Ayya Sudinna (Modified Ayyā Sudinnā + Brahmāli edition) and the alternative Pali recordings (Santipada edition).

Full credits and edition links are on each deck's AnkiWeb sharing page.
