# Qwen3-8B fixed-retrieval baseline

This is the one-shot retrieval baseline between direct generation and the later retrieval-and-revision agent. It uses the same local `qwen3:8b` model, JSON entry schema, and Ollama options as `scripts/run_direct.py`. For each target character, it makes **one retrieval and one model call**, with no second search or revision.

## Frozen retrieval rule

The only searchable file is `data/splits/discovery.jsonl`. For each word in `data/splits/target_words.json`, find chapters whose **Chinese text contains the exact character**, sort matches by `passage_id`, and take the first eight. Give Qwen the full Classical Chinese chapter and its paired James Legge English translation. This is a deliberately simple keyword baseline, not a semantic search system. The rule and `K=8` were set before scoring this method on dev; do not reselect passages based on the results.

With the current two-word split, the expected passage IDs are:

| Word | Discovery matches | First eight IDs |
|---|---:|---|
| 道 | 34 | LY01.02, LY01.05, LY01.12, LY01.14, LY02.03, LY04.05, LY04.08, LY04.09 |
| 信 | 17 | LY01.04, LY01.05, LY01.07, LY01.13, LY02.22, LY07.01, LY08.13, LY12.07 |

The text pairs have only been **structurally aligned** as a whole; their meaning has not all been checked by a person. The saved `evidence_passage_ids` identify what the model saw, not verified support for every generated sense. Review any example you plan to cite in the final paper. The BNU workbook, reference senses, `evaluation/` labels, `dev.jsonl`, and `test.jsonl` are never loaded by this script.

## Run

Install and start Ollama and download `qwen3:8b` once on the computer that runs the experiment (see [RUN_QWEN.md](RUN_QWEN.md)). From any terminal location, run:

```bash
python3 /path/to/analects-lexicon-agent/scripts/run_fixed_retrieval.py
```

Or run one word with `--word 道` or `--word 信`. The script always locates project data relative to itself. Do not edit the split or target list for an individual run.

Each run saves `config.json`, one `*_retrieval.json` per word, the exact `*_request.json`, raw `*_response.json`, and `lexicon.jsonl` under `outputs/qwen_fixed_retrieval/<run_id>/`. The config includes a SHA-256 hash of the discovery file, the model digest, Ollama version, the fixed rule, and inference settings. `lexicon.jsonl` uses the same sense and word fields as the direct baseline. A completed run has both `道` and `信` entries and prints `Completed`.

## Evaluate on dev

Generate a human scoring sheet without supplying dev labels to the model:

```bash
python3 scripts/prepare_dev_scoring.py \
  --lexicon outputs/qwen_fixed_retrieval/RUN_ID/lexicon.jsonl \
  --method qwen_fixed_retrieval
```

Replace `RUN_ID` with the actual saved directory name. The resulting `evaluation/dev/scoring_qwen_fixed_retrieval.csv` is for the two reviewers to fill using the same scoring rubric as `scoring_qwen_direct.csv`. Keep the test annotations sealed until the final method and settings are chosen.

## First pilot run: 2026-12-23

The first completed two-word run is `outputs/qwen_fixed_retrieval/20261223T000737_273958Z/`. Both calls ended normally with the same `qwen3:8b` model digest (`500a1f067a9f...`) and generation options recorded in the earlier direct runs. The model proposed four senses for 道 and four for 信. For 道, Ollama reported 1,381 prompt tokens, 138 generated tokens, and 52.5 seconds; for 信, 1,441 prompt tokens, 120 generated tokens, and 41.7 seconds. These are **generation counts, not correctness results**. The first run's 25-row dev sheet is `evaluation/dev/scoring_qwen_fixed_retrieval.csv` (16 道 occurrences and 9 信 occurrences). Human scoring is pending.

## English translation of the actual Chinese user prompt

The code in `scripts/run_fixed_retrieval.py` is authoritative. The translation here is for reviewers and should not be sent to Qwen as a replacement:

“Create a Classical Chinese–English bilingual entry for the target character `{word}` in *The Analects*. Below are Classical Chinese chapters and James Legge's English translations from one fixed retrieval. Based only on these chapters, list distinct senses of the target character that the chapters support; these chapters may not cover all uses in *The Analects*. Give each sense a short modern Chinese explanation and a corresponding short English definition; do not split synonymous paraphrases into separate senses. The English translation helps interpret context; do not treat a whole translated sentence as the target word's meaning. Do not use other corpora, dictionaries, or retrieval tools. Do not invent example sentences, quotations, chapter numbers, or references. Omit uncertain senses; if none can be proposed, return an empty `senses` array. Return only JSON conforming to the supplied schema.” The retrieved passages then follow in the same user message.

The system message is the same as in the direct Qwen baseline. Both Qwen conditions use `temperature=0`, `seed=42`, `think=false`, `num_ctx=4096`, and `num_predict=2048`. Hardware and Ollama version can still affect exact reproducibility.
