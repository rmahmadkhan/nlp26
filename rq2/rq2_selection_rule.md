# RQ2 item selection rule (seed 42)

Population: the 366-item sample used for RQ1 (`share/nlp_project_sample366.jsonl`). Target: about 300 items.

1. **Pre-screen "has English terms"** (before any model is involved): the Roman Urdu question shares at least one content word (4+ letters, not a common English
   function word) with the English question, or the Urdu-script question contains Latin letters. 338 of 366 items pass; 28 are excluded because the Roman Urdu and
   Urdu questions are fully in Urdu words (e.g. "Munh se saans lene ki tashkhis ..."), so editing could not change them.
2. **Tier 1**: pre-screen pass AND the Urdu question is complete in the U-MIRAGE release: 268 items, all taken (RU and UR sides drafted).
3. **Tier 2**: pre-screen pass AND the Urdu question is truncated in the release (70 items, all of which pass the pre-screen). 32 are drawn at random with
   `random.Random(42)` (from the list sorted by uid) to reach 300. Only the RU side is drafted: an edited version of a cut-off Urdu question could not be compared with a
   complete one, and the RQ1 re-run will use the re-translated Urdu questions for these items, which have no original to compare against.
4. Result: 300 items (RU 300 rows, UR 268 rows = 568 item-script rows). Sources: medmcqa 189, mmlu 37, bioasq 31, pubmedqa 22, medqa 21.

The pre-screen is only a filter; the actual terms are found by the model afterwards. After drafting, 22 rows (13 RU, 9 UR) contain no English term at all and
another 184 rows have only terms that stay in English (no common Urdu equivalent), so 206 rows are unchanged and 362 rows actually change (191 RU, 171 UR).
