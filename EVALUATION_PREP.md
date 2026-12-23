# Preparing the human evaluation set

The evaluation-preparation script reads an **already fixed** dev or test split. It does not change the split, run a language model, infer a meaning, or align Chinese words automatically to words in James Legge's English translation. It exports every occurrence of each target character, one joint annotation sheet, and a separate lookup table of possible BNU senses. The BNU table covers uses outside *The Analects*, so its rows are **candidates**, not gold answers.

## Generate the sheets

From the project directory, install the one dependency used to read the BNU workbook and run:

```bash
python3 -m pip install -r requirements.txt
python3 scripts/prepare_evaluation.py --split dev
```

For `--split dev`, the default output is `evaluation/dev/`; use this sheet to inspect baseline errors and improve the method. The script still defaults to `--split test` for compatibility, which writes to `evaluation/pilot/`. **The current `evaluation/pilot/annotations.csv` already contains the team's test labels; do not rerun into that directory or use those labels for tuning.** The script refuses to overwrite an existing annotation sheet. To regenerate from changed inputs, choose a new directory with `--out` and document why the inputs changed. Do not change test chapters after looking at model scores.

| File | Use |
|---|---|
| `dev_occurrences.csv` or `test_occurrences.csv` | All target occurrences in the chosen split, with one occurrence marked as `⟦word⟧` per row. This is the source list; do not enter labels here. |
| `annotations.csv` | One initially blank sheet for the team's joint, discussed judgments. The current pilot copy has already been filled by the team. |
| `bnu_candidate_senses.csv` | Sense IDs, Chinese glosses, and examples extracted from the existing BNU workbook for the target characters. Some senses are from other eras and do not occur in *The Analects*. |
| `manifest.json` | Target counts and hashes of the exact inputs used. |

CSV files use UTF-8 with a byte-order mark so Chinese text opens more reliably in spreadsheet applications. The marker appears around **only one** occurrence in each row. If a chapter contains the same character twice, there are two rows with different occurrence numbers and offsets.

## What the team does

1. Review each row together. The English text is James Legge's chapter-level translation. If you notice a chapter mismatch or another source problem, record it in `notes_zh` and do not use that occurrence for scoring until it is resolved.
2. Read the marked Chinese occurrence in context. Consult `bnu_candidate_senses.csv` and, if needed, the original BNU workbook. Enter the best matching **sense ID** in `bnu_sense_id` only if appropriate: these IDs look like `s1`, `s2`, and so on. Values such as `w29` and `w118` are **word IDs**, not sense IDs; they cannot identify a meaning. Write a short modern Chinese `meaning_zh`. If no BNU sense fits, write `none` as the ID and explain the meaning. The full English translation is supporting context, not a word-level gold alignment.
3. Use `notes_zh` for brief explanations, uncertainties, or source issues. The team can summarize representative decisions in English in the report for a reviewer who does not read Chinese. Do not use a model's generated gloss as the gold answer.
4. For **dev**, start with approximately five or six informative occurrences per word. You can leave the other rows blank; dev is for diagnosing errors and choosing settings, not the final reported test score. Compare methods on the same reviewed dev rows. For **test**, preserve the team's completed labels and score only after the method is frozen.
5. Record jointly agreed decisions and uncertainties in the sheet. In the report, describe this as **joint consensus annotation**, not two independent annotations; do not report inter-annotator agreement. Exclude a test occurrence from the main score only for a documented data or meaning ambiguity, never because a system answered it incorrectly.

Keep these files **outside the agent's retrieval inputs**. The agent should read reviewed passages from discovery only. It must not read `evaluation/`, the dev or test split, or the BNU workbook. Human researchers may use dev results to change prompts and workflow; test results are reserved for the final comparison.

## Review a generated lexicon on dev

The completed dev annotation sheet is the team's **reference answer**, not a model score. To compare it with a generated lexicon, create a separate scoring sheet. The existing Qwen direct baseline was saved as two one-word runs, so pass both files:

```bash
python3 scripts/prepare_dev_scoring.py --method qwen_direct \
  --lexicon outputs/qwen_direct/20261221T165953_631997Z/lexicon.jsonl \
  --lexicon outputs/qwen_direct/20261222T103527_441405Z/lexicon.jsonl
```

This writes `evaluation/dev/scoring_qwen_direct.csv` and never changes the reference annotation sheet. For each dev occurrence, the scoring sheet shows the team's Chinese meaning and the model's English senses. Reviewers jointly fill:

- `matching_sense_id`: the model's `S1`, `S2`, etc. that best explains the occurrence; leave blank when none matches.
- `coverage_score_0_1_2`: `2` = accurate and specific, `1` = partly right or too broad, `0` = missing or wrong. Count only `2` as correct coverage in the main metric.
- `error_type`: for example `correct`, `missing`, `too_broad`, or `wrong`; explain difficult cases in `reviewer_notes`.

The script only joins files. It does **not** infer a semantic match, translate BNU glosses, or score the model automatically. Use dev errors to improve the method. Do not compare against the completed test answers until the methods are finalized.
