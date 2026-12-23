# Team handoff: Analects lexicon agent

## Current result (two-character pilot)

The target characters are `道` and `信`. The fixed chapter split contains 349 discovery, 75 dev, and 75 test chapters from 499 Classical Chinese–James Legge English pairs. The BNU workbook is a human reference source; the models read only discovery passages. Both dev and test reference sheets were annotated by joint team consensus. There was no independent double annotation.

We compared three completed Qwen3:8b methods: E2 direct generation, E3 one fixed retrieval of the first eight matching discovery chapters, and E4 an agent that reads four initial chapters, chooses up to four more after viewing candidate previews, and revises once. E4 with up to two revisions was tried on dev only. The team chose E4 with one revision for the main test comparison before scoring test; the two-revision setting tied on dev row by row and needed more model calls. E1 GPT-5 direct is prepared in code but has no completed output because Azure deployment quota was unavailable. Do not invent an E1 result.

The same 25 target occurrences were scored for each condition on dev and test. A score of 2 means the generated lexicon has an accurate, specific sense for the occurrence; 1 means partial or overly broad coverage; 0 means missing or wrong. The primary metric is the number of 2 scores divided by 25, with per-character results. Ordinal points are secondary.

| Condition | Dev: 2 scores / 25 | Test: 2 scores / 25 | Test 道 / 17 | Test 信 / 8 | Test 0 / 1 / 2 counts | Test ordinal / 50 | Completed model calls |
|---|---:|---:|---:|---:|---:|---:|---:|
| E2 Qwen direct | 18 | 12 (48%) | 8 | 4 | 2 / 11 / 12 | 35 | 2 |
| E3 Qwen fixed retrieval | 20 | 13 (52%) | 8 | 5 | 4 / 8 / 13 | 34 | 2 |
| E4 Qwen agent, one revision | 20 | 13 (52%) | 8 | 5 | 4 / 8 / 13 | 34 | 4 |

E3 and E4 have identical 0/1/2 test scores for all 25 occurrences. Compared with E2, E3 improves five occurrence scores, worsens four, and ties on sixteen. Exact coverage rises by one occurrence, while ordinal points fall by one. The new retrieval conditions better cover some political or ethical uses of `道` and `信`, but miss some concrete road/path and method uses of `道`. All three miss the adverbial `信` meaning “indeed/truly” in `LY14.14`. This is a small pilot with two characters and 25 test occurrences; it does not demonstrate a reliable advantage for the agent over the simpler retrieval baseline. E4 costs more model calls and prompt tokens. No training or fine-tuning was done.

The optional generated-sense and citation-support review was skipped to save time. Therefore do not report sense precision, citation validity, or a claim that the final lexicon as a whole is fully verified. A valid cited chapter ID does not prove semantic support. Joint consensus annotation also means no inter-annotator agreement can be reported. The English translations provide chapter context, not word-level alignments.

## What is already in this repository

- `data/raw/pg4094.txt` and `data/processed/`: bilingual source text, cleaned chapter pairs, and cleaning report.
- `data/splits/`: the **frozen** discovery/dev/test chapter files, manifest, and two-word pilot target list.
- `evaluation/dev/` and `evaluation/pilot/`: human reference annotations, BNU candidate tables, and completed scoring CSVs. The optional sense/citation review templates in `evaluation/dev/` are blank and were not part of the results above.
- `outputs/`: saved Qwen requests, responses, lexicons, configuration, and Agent traces. Retain failed Agent attempts in the experiment log as evidence of protocol corrections.
- `scripts/` and `RUN_*.md`: reproducible commands for E2, E3, E4, the pending E1, and evaluation preparation. `TEST_EVALUATION.md` records the test protocol and frozen run choices.

## Next work: expand characters without changing the pilot

1. **Save a pilot commit first.** The current folder has no local `.git`; `git rev-parse --show-toplevel` currently points to the user's home directory. Initialize Git inside this project folder before `git add .`, so the project becomes its own repository. Keep the GitHub repository private for team collaboration. Never commit Azure keys or local `.env` files. Check the redistribution terms of the BNU workbook and bundled source text before any public release.
2. **Choose a small expansion from discovery/dev only.** Aim for about four to six additional characters first, then decide whether eight to twelve total characters are feasible. Possible candidates to screen are `行`, `言`, `知`, `德`, and `事`; these are leads, not validated target choices. Check that each has enough discovery evidence, at least a few dev/test occurrences, distinct meanings in context, and understandable English translations. Do not choose targets based on pilot test errors or test score gains.
3. **Preserve the fixed chapters and pilot files.** Do not rerun `scripts/split_data.py`, change its seed, overwrite `data/splits/target_words.json`, or replace `evaluation/pilot/`. Create a separate expanded target-list file and a new evaluation directory. Add a `--targets` option (or equivalent) to the run and evaluation scripts, because they currently read the two-word target list.
4. **Run expansion in small batches on a MacBook Air.** Run one character at a time with the same Qwen model and settings. For each new character, save E2, E3, and one-revision E4 outputs and exact run IDs. Do not use BNU or dev/test text as model input. Keep failure logs and timing/token counts. E1 can be added if a real GPT-5 Azure deployment becomes available; otherwise report it as unavailable.
5. **Evaluate the expanded set separately.** Prepare new dev and test reference sheets; jointly review meanings using the same rubric. Use dev to make any remaining choices, freeze the protocol, then score test. Do not retune methods using the already opened two-word pilot test. Report expanded results separately from the pilot, with word counts and exact denominators.
6. **Finish the deliverables.** Write (a) an experiment log covering data preparation, all runs, failures, fixes, settings, and costs, and (b) a paper-style report with the research question, methods, baselines, test results, error analysis, limitations, and reproducibility details. Provide a simple runnable lookup/demo for the generated lexicon if the course deliverable requires a user-facing system. Label model output as unreviewed unless you perform a separate resource review.

## Sharing through GitHub

After reviewing the files to be shared, run inside `analects-lexicon-agent`:

```bash
git init -b main
git add .
git status --short
git commit -m "Save two-character pilot"
```

Create an empty **private** GitHub repository, add its URL as `origin`, and push. The teammate first uses `git clone <repository-url>`; on later updates, use `git pull` inside that clone. Work on a separate expansion branch and commit the new target configuration, code changes, results, and report drafts. The repository does not need Ollama model weights; each laptop installs `qwen3:8b` locally.
