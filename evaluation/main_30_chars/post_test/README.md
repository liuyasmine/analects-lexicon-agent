# Post-test human curation (separate from evaluation)

This directory prepares a human-assisted dictionary update after the 78-example test was scored. The frozen base is E3 Qwen fixed retrieval, run `20261225T161329_218391Z`. Its original `lexicon.jsonl` and test scores must remain unchanged.

`candidate_review.csv` lists the 19 E3 test occurrences scored 0 or 1, across 9 characters. A low score flags a possible omission or imprecise definition; it does not automatically justify adding a new sense. The input hashes and selection rule are in `manifest.json`.

Review each row using the Classical Chinese context, the Legge translation, and the BNU candidates. Fill `review_decision` with `add_sense`, `revise_sense`, `add_usage_note`, `no_change`, or `uncertain`. Use `merge_group` to give multiple occurrences of the same distinct sense one shared label, such as `得_ability`. For a revision, put the existing E3 `S` ID in `related_existing_sense_id`. Write short, manually checked definitions in `curated_definition_zh` and `curated_definition_en` only for additions or revisions. Record doubtful or compound-specific cases in `curator_notes`.

Do not equate every scored occurrence with a separate sense. In particular, two `得` examples may support one ability sense, while `天下`, `士師`, and `與其` may need a construction or compound note instead of a new single-character sense. Check whether the `諸` examples represent the same contraction before merging them.

After joint review, create a **new** curated lexicon artifact from a copy of the E3 entries, with provenance for every human change: source example IDs, action, reviewer, and a `post_test_human_curated` status. Keep it separate from the machine-generated E3 and E4 outputs. The curated resource may be shown in the final interface or appendix, but its coverage on these same 78 examples is not a new held-out test result. Report the original E2/E3/E4 comparison unchanged. A new untouched sample would be needed to evaluate the curated resource independently.

The completed review is built by `scripts/build_post_test_lexicon.py` into `outputs/post_test_curated_e3/curation_v1/`. It preserves all 30 E3 entries, records every revised or added sense and usage note in `changes.json`, and keeps the original eight retrieved E3 chapters under `base_retrieved_passage_ids` rather than claiming that each human addition is supported by them. The updated sense definitions are supported by the recorded **test** example IDs and must not be used as evidence of independent test performance. Run the builder with a new `--out` directory if the review is edited again; it refuses to overwrite an existing curated version.

## Human resolution before building

The team unified all three proposed revisions of `中` S1 into one Chinese and one English definition covering middle, inside and midway. The team also corrected test example `LY06.04_諸_01` from `之於` to sentence-final `之乎`; the BNU sense ID is now `none` because the supplied BNU candidate table lacks that contraction. The human scores already used the `之乎` reading and were checked without changing their 0/1/2 values. The previous and corrected file hashes are recorded in `manifest.json`. This is a reference-annotation correction, not a model improvement.
