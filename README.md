# Anki Split — Bhikkhunī Pātimokkha decks

This repository is the home for two Anki shared decks:

- **Pali Bhikkhunī Patimokkha Memorizing** — the complete Bhikkhunī Pātimokkha, with origin stories, analysis (Vibhaṅga) and non-offence clauses.
- **Pali Bhikkhunī Patimokkha Memorizing for Bhikkhunī** — the same material arranged for memorization, with long rules split into sentence-sized sub-notes.

Both decks have Pali and English, two editions on every card (**Modified Ayyā Sudinnā + Brahmāli (based on PTS)** and **Santipada**), Pali audio, and a text-size selector.

## Found an error or problem? Please report it

If something on a card is wrong — a typo, missing or duplicated text, a wrong translation, an audio problem, a display/layout problem, or an error message — please open an issue so it can be checked and fixed:

**➡️ [Open a new issue](https://github.com/DiamondNg/Anki-Split/issues/new)**

You will need a free GitHub account. Before reporting, please make sure you are using the latest version of the deck from AnkiWeb.

### What to include in the issue

The more of these details you can give, the easier it is to find and fix the problem:

1. **Which deck** — `Pali Bhikkhunī Patimokkha Memorizing` or `Pali Bhikkhunī Patimokkha Memorizing for Bhikkhunī`.
2. **Which card / note** — the **`noID`** shown at the top of the card (for example `BI VIN PAT PC 155` or `BI VIN PAT BI PC 155`), and the rule name/number if shown.
3. **Which side** — Pali → English or English → Pali.
4. **Which edition** — the edition selected with the toggle: **Modified Ayyā Sudinnā + Brahmāli (based on PTS)** or **Santipada**.
5. **What is wrong** — quote the exact text if you can, and say what you expected instead. For audio problems, say which rule/audio it is and whether the audio is missing, wrong, or does not play (and whether it happens on autoplay, when clicking replay, or when switching edition).
6. **Anki version and device** — desktop (Windows/macOS/Linux), AnkiMobile or AnkiDroid, and the Anki version number.
7. **Screenshots** — if possible, drag and drop a screenshot of the card into the issue. If an error message or popup appears, please include its full text.
8. **One issue per problem** — separate problems are easier to track separately.

Please do not include personal or private information, and do not upload your whole Anki collection or audio files. For checking a card, you can use **Browse → Preview** in Anki and include a screenshot of that.

## Repository contents

| Folder / file | What it is |
| --- | --- |
| `templates/` | Anki note type card templates (HTML), styling (CSS) and deck-option snapshots |
| `scripts/` | Helper scripts used to build, check and sync the deck data |
| `reviews/` | Review and audit reports for the deck contents |
| `backups/` | JSON backups of fields before corrections were applied |
| `source_repo/` | Archived reference exports and upstream files from the original deck-split project |
| `CLAUDE.md`, `memory.md` | Working notes and change history for the project |

## Sources and credits

- **Pali:** Chaṭṭha Saṅgāyana edition (via SuttaCentral).
- **English story and analysis:** Bhikkhu Brahmali's SuttaCentral translation (Bhikkhu Vibhaṅga where a rule is shared with bhikkhus).
- **Santipada edition:** *Bhikkhunī Pātimokkha, Fourth Edition* (2019), published by Santipada and printed by Friends of Early Buddhist Teachings (FoEBT); Pali text with English based on the translation by Ṭhānissaro Bhikkhu; edited by Sujato Bhikkhu, Tapassi Bhikkhu, Adhimuttā Bhikkhunī, Jāgariyā Sāmaṇerī, Tathālokā Bhikkhunī and Nimmalā Bhikkhunī.
- **Audio:** Ayya Sudinna (Modified Ayyā Sudinnā + Brahmāli edition) and the alternative Pali recordings (Santipada edition).

Full credits and edition links are on each deck's AnkiWeb sharing page.
