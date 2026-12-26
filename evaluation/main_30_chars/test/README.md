# Human Evaluation: Main Experiment (30 Characters)

This directory evaluates `data/splits/target_words_main_30.json`. The two-character pilot is stored separately under `evaluation/pilot_2_chars/`. The scripts prepare CSV sheets and summarize human judgments; they do not assign meanings or scores.

## 1. Complete the reference annotations

Start with **reference_annotations.csv** and determine each occurrence's meaning independently of the generated dictionaries.

| Field | What the reviewers enter |
|---|---|
| `meaning_zh` | The target character's meaning in this particular context |
| `bnu_sense_id` | A suitable reference sense ID; enter `none` when no candidate fits. This is not the reference word ID. |
| `notes_zh` | An explanation of ambiguity or an annotation decision, when needed |

Keep the source columns unchanged. A spreadsheet application may be used, but save the file as UTF-8 CSV. Consult the Chinese context, Legge's English translation and the BNU candidates; do not construct the reference answer from a generated lexicon.

The fixed test split contains 253 occurrences of the selected source forms. Sampling at most three occurrences per target with seed 42 gives **78 occurrences across 28 characters**. 舉 and 多 have no test occurrences. They remain generation targets with unavailable test coverage, rather than zero scores; they are not replaced after inspecting the test data.

`test_occurrences.csv` retains all 253 occurrences. `bnu_candidate_senses.csv` contains 372 original reference rows and source-row pointers; several rows may share a sense identifier. These candidates are not a verified answer key. The English text provides complete chapter context, not independently verified word alignment.

## 2. Prepare a scoring sheet from a completed run

The supplied `scoring_*_template.csv` files are blank layout previews. The current main comparison is E1 GPT-5 direct, E2 Qwen direct, E3 Qwen fixed retrieval and E4 Qwen Agent with at most one revision. The three templates cover E2–E4. Generate E1 scoring from the real completed GPT lexicon with `--method gpt5_direct`; no GPT meanings or scores are prefilled. They use the same 78 examples; reference meanings, generated entries, run IDs and human scores remain blank. `reference_status=pending` is a workflow label, not a score.

Once the reference is complete and the selected model run has finished, generate a new scoring sheet. Run this command from the project root and replace `RUN_ID` with the actual directory name:

```bash
python3 scripts/prepare_scoring.py \
  --split test \
  --targets data/splits/target_words_main_30.json \
  --annotations evaluation/main_30_chars/test/reference_annotations.csv \
  --method qwen_direct \
  --lexicon outputs/qwen_direct/RUN_ID/lexicon.jsonl
```

This creates `scoring_qwen_direct.csv`, leaving the blank template intact. For the other conditions, use:

| Condition | `--method` | Lexicon path |
|---|---|---|
| E3 Qwen Fixed Retrieval | `qwen_fixed_retrieval` | `outputs/qwen_fixed_retrieval/RUN_ID/lexicon.jsonl` |
| E4 Qwen Agent — Up to 1 Revision | `qwen_agent_1rev` | `outputs/qwen_agent/RUN_ID/lexicon.jsonl` with `max_revisions=1` |
| E1 GPT-5 Direct Generation | `gpt5_direct` | `outputs/gpt5_direct/RUN_ID/lexicon.jsonl` |

Use the same reference examples for every method. A new model call on a test sentence is not part of this evaluation procedure.

## 3. Enter human scores

| Field | What the reviewers enter |
|---|---|
| `matching_sense_id` | The corresponding generated sense, such as `S1`; leave blank if none matches |
| `coverage_score_0_1_2` | **2**: accurate and specific; **1**: partly correct or too broad; **0**: wrong or missing |
| `error_type`, `reviewer_notes` | Additional explanation where needed |

Different wording may express the same meaning. Judge semantic coverage rather than exact text equality. If annotation is completed through joint discussion, report **joint consensus annotation**; it is not independent double annotation.

## 4. Summarize completed scoring sheets

```bash
python3 scripts/summarize_scores.py \
  --scores evaluation/main_30_chars/test/scoring_gpt5_direct.csv \
           evaluation/main_30_chars/test/scoring_qwen_direct.csv \
           evaluation/main_30_chars/test/scoring_qwen_fixed_retrieval.csv \
           evaluation/main_30_chars/test/scoring_qwen_agent_1rev.csv \
  --targets data/splits/target_words_main_30.json \
  --out evaluation/main_30_chars/test/comparison.csv
```

Omit methods that have not actually been completed. The primary measure is the number of score-2 examples divided by the number of scored examples. Blank scores are unfinished work, not zeros. The summary script requires completed scores on matching reference examples. It writes overall and per-character results without inferring any semantic judgment.

Occurrence coverage does not measure the correctness of every generated sense or the semantic support of every citation. Those require the separate sense and citation review sheets.
