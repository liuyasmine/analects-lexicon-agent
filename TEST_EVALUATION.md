# Frozen two-word test evaluation

This is the held-out **two-word pilot** for `道` and `信`. The team completed the test reference annotations before comparing the generated lexicons. The 25 occurrences are in test chapters only: 17 for `道` and 8 for `信`. The script checks the frozen split hashes, the test occurrence list, and chapter separation before creating a scoring sheet. It does not call an LLM or assign scores.

## Decision made before test scoring

The main comparison is E2 Qwen direct, E3 Qwen plus one fixed retrieval, and E4 Qwen agent with **one allowed revision**. On the same 25 scored dev occurrences, all three tied at 43/50; E4 with two allowed revisions also tied on every dev row and made one more model call in total than E4 one revision. We therefore use the one-revision E4 as the main Agent condition. The two-revision result remains a dev ablation and is not selected using test scores. GPT-5 direct (E1) has no completed run because Azure deployment quota was unavailable; report it as pending or unavailable unless a real run is completed under the same protocol.

Use the existing, completed lexicons below. Do not rerun or edit a lexicon after viewing test scores.

```bash
python3 scripts/prepare_dev_scoring.py --split test --method qwen_direct \
  --lexicon outputs/qwen_direct/20261221T165953_631997Z/lexicon.jsonl \
  --lexicon outputs/qwen_direct/20261222T103527_441405Z/lexicon.jsonl

python3 scripts/prepare_dev_scoring.py --split test --method qwen_fixed_retrieval \
  --lexicon outputs/qwen_fixed_retrieval/20261223T000737_273958Z/lexicon.jsonl

python3 scripts/prepare_dev_scoring.py --split test --method qwen_agent_1rev \
  --lexicon outputs/qwen_agent/20261223T004449_358192Z/lexicon.jsonl \
  --lexicon outputs/qwen_agent/20261223T005014_994057Z/lexicon.jsonl
```

These commands create three distinct `evaluation/pilot/scoring_*.csv` files and refuse to overwrite existing files. The student team jointly reviews every row with the same dev rubric: enter the best matching generated `S` ID (blank if none), then `2` for an accurate and specific sense, `1` for partially correct or overly broad, or `0` for wrong or missing. Use `reviewer_notes` for ambiguous decisions. Make the same decision rule for all three methods. The reference `meaning_zh` and BNU ID are human judgments; neither is an automatic model score. The full English translation is chapter context, not a word-by-word alignment.

For each method, report exact coverage as `number of 2 scores / 25`, and separately for `道` (`/ 17`) and `信` (`/ 8`). You may also report the ordinal total out of 50 and counts of 0, 1, and 2. State that the test reference was agreed jointly, so no inter-annotator agreement was measured. Do not claim sense precision or evidence validity: the optional resource review was skipped, and valid citation IDs alone do not prove semantic support.

This test is only for the two-word pilot. If adding words later, choose and freeze those words from discovery/dev information, keep the chapter split unchanged, and prepare new human reference labels without using the pilot test scores to tune the method. Report any expanded evaluation separately and describe its timing and selection rules.
