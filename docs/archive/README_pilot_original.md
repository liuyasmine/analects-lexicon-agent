# Analects bilingual lexicon agent — two-word pilot

This student project studies whether a retrieval-and-revision agent can build a more accurate, better evidenced Classical Chinese–English lexicon for *The Analects* than direct generation. The current folder contains a **completed two-character occurrence-coverage pilot**, not a finished or fully reviewed lexicon. The pilot targets are `道` and `信`. See [TEAM_HANDOFF.md](TEAM_HANDOFF.md) for the dev/test results and expansion plan.

A separate **30-character expansion list** and 60 AI-proposed discovery-use contrasts are now prepared in `data/splits/target_words_expanded.json` and `evaluation/expanded30/selection/`. The expansion excludes 道 and 信. Team review of the proposed sense contrasts is pending; no completed expanded model runs or test scores are claimed. See [RUN_VERCEL_GPT5.md](RUN_VERCEL_GPT5.md) for registration, API keys, and commands for all four methods.

## Current files

| Path | Purpose |
|---|---|
| `data/raw/pg4094.txt` | Project Gutenberg 4094 bilingual text, with Classical Chinese and James Legge's English translation. |
| `data/processed/parallel_passages.jsonl` | 499 chapter-level pairs and source metadata. Structural alignment does not imply manual semantic validation. |
| `data/splits/{discovery,dev,test}.jsonl` | Fixed chapter-level split: 349, 75, and 75 chapters respectively. |
| `data/raw/1113_icip_ancient_chinese_annotation_corpus.xlsx` | Reference data for human evaluation; do not provide it to the agent. |
| `scripts/clean_analects.py` | Reassembles the checked source edition and records chapter-label repairs. |
| `scripts/split_data.py` | Creates the deterministic pilot split. **Do not rerun after final evaluation or change targets to obtain a better test split.** |
| `scripts/run_direct.py` | Runs the local Qwen direct-generation baseline. See [RUN_QWEN.md](RUN_QWEN.md). |
| `scripts/run_fixed_retrieval.py` | Runs the one-shot Qwen keyword-retrieval baseline from discovery only. See [RUN_FIXED_RETRIEVAL.md](RUN_FIXED_RETRIEVAL.md). |
| `scripts/run_agent.py` | Runs the bounded Qwen retrieval-and-revision pilot from discovery only. See [RUN_AGENT.md](RUN_AGENT.md). |
| `scripts/run_azure_gpt5_direct.py` | Runs the comparable GPT-5 direct-generation baseline through an Azure deployment. See [RUN_AZURE_GPT5.md](RUN_AZURE_GPT5.md). |
| `scripts/run_vercel_gpt5_direct.py` | Runs the same GPT-5 direct baseline through Vercel AI Gateway, without creating an Azure deployment. See [RUN_VERCEL_GPT5.md](RUN_VERCEL_GPT5.md). |
| `data/splits/target_words_expanded.json` | Separate 30-character expansion list; excludes the completed 道/信 pilot and contains no sense labels. |
| `scripts/prepare_expanded_targets.py` | Reproduces the selected list, discovery counts and 60 AI-proposed use contrasts from the saved screening decisions; no model calls. See `evaluation/expanded30/selection/TARGET_SELECTION.md`. |
| `scripts/prepare_evaluation.py` | Lists target occurrences in the fixed dev or test split and exports one joint annotation sheet plus BNU candidate senses. See [EVALUATION_PREP.md](EVALUATION_PREP.md). |
| `scripts/prepare_dev_scoring.py` | Joins reviewed dev or test examples with a generated lexicon for human scoring; it does not judge meanings automatically. Use `--split test` for the frozen pilot test. See [TEST_EVALUATION.md](TEST_EVALUATION.md). |
| `scripts/prepare_resource_review.py` | Prepares separate human sense-correctness and cited-passage-support review sheets from generated lexicons. See [RUN_AGENT.md](RUN_AGENT.md). |

The split files contain distinct chapter IDs. In this version, `LY15.39` belongs to **discovery**, so it must not be used as an unseen test example. Use a chapter already in `test.jsonl` for that purpose. A passage must also be manually checked before it is used as evidence or gold evaluation data. All current chapter pairs retain the label `structurally_aligned_pending_content_review`.

## Quick start

Open a terminal in your own copy of this folder. Install and start [Ollama](https://ollama.com/download), then download the model **once on that computer**:

```bash
cd /path/to/analects-lexicon-agent
ollama pull qwen3:8b
python3 scripts/run_direct.py --word 信
```

If the same computer already generated `道` using `qwen3:8b`, skip `ollama pull` and run the Python command directly. A different computer has a separate local model store and must download its own copy. Python 3.10+ is recommended. The direct-generation script uses no third-party Python packages; the evaluation-preparation script uses `openpyxl` to read the BNU workbook.

The script writes each run to a new directory under `outputs/qwen_direct/`. The exact Chinese prompt and its English translation are documented in [RUN_QWEN.md](RUN_QWEN.md). Keep the Chinese prompt unchanged when comparing baseline runs; translating it into English would change the experiment.

## Reproducibility and next work

- The agent must read **discovery only**. Use **dev** for selecting prompts or loop settings and **test** only for final evaluation. Gold sense labels and the reference workbook must remain outside the agent's inputs.
- Audit the individual Chinese–English passages selected for retrieval and evaluation. The preprocessing script verifies structure, not the meaning of every translation.
- The two-character pilot's held-out Qwen test scoring is complete. Its Qwen lexicons and split are frozen; GPT-5 direct remains pending. Its Azure route was blocked by deployment quota; a Vercel AI Gateway route is now available in code (see [RUN_VERCEL_GPT5.md](RUN_VERCEL_GPT5.md)). No real Vercel completion has been verified yet. The optional sense and citation review has not been completed. Expand targets in a separate configuration and evaluation directory after saving this pilot state.
- Record the method, exact prompt, model digest, data version, settings, outputs, time, and failures for every experiment. Do not treat generated entries marked `unreviewed` as validated lexicon entries.

GitHub is useful for two-person collaboration but is **not required by these scripts**. The project uses paths relative to its own location. A shared private repository can hold code, documentation, small reviewed data, and representative results; do not commit API keys, model weights, or source material whose redistribution terms have not been checked. The instructor's code submission and run instructions should work from an ordinary copy of this folder, whether obtained through GitHub or another permitted submission route.
