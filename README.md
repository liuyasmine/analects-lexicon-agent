# Analects Lexicon Agent

We build a small Classical Chinese–English lexicon from *The Analects* and James Legge's English translation. Four methods generate entries for the same 30 characters. The repository includes their saved outputs, human evaluation, and an English/Chinese web interface.

## Quick start: inspect the saved results

Use Python 3.10 or newer. From the project directory, run the commands for your operating system. **The interface needs neither Ollama nor an API key.**

macOS or Linux:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/run_ui.py
```

Windows PowerShell:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts\run_ui.py
```

Open the address printed in the terminal, usually `http://127.0.0.1:8000`. Search for a character, switch between the four methods, and inspect its definitions, source passages, and Agent trace. The interface only reads saved files. Press Ctrl+C in the terminal to stop it. Its local data API is documented at `/docs`.

## Run the Agent for one character

Start Ollama and download `qwen3:8b` once with `ollama pull qwen3:8b`. Ollama must be running when you generate an entry. The following example runs the Agent for **君**, one of the selected targets, and saves a new timestamped directory under `outputs/qwen_agent/`.

macOS or Linux:

```bash
.venv/bin/python scripts/run_qwen_agent.py --word 君 --max-revisions 1 --num-ctx 16384
```

Windows PowerShell:

```powershell
.\.venv\Scripts\python.exe scripts\run_qwen_agent.py --word 君 --max-revisions 1 --num-ctx 16384
```

The model needs enough memory for a 16,384-token context. One character may still take several calls. Refresh the interface to see the new run. The same script can process all 30 targets by omitting `--word`.

### Let the Agent use the tools through the API

The Agent has two corpus tools: `search_corpus` finds the construction chapters that contain a character, and `get_passages` reads complete chapters. By default it calls them as Python functions. It can also call them through the project's HTTP API. Keep `run_ui.py` running in one terminal, then run this in another, using the address that the first terminal prints:

```bash
.venv/bin/python scripts/run_qwen_agent.py --word 君 --max-revisions 1 --num-ctx 16384 --tools-api http://127.0.0.1:8000
```

On Windows, start the command with `.\.venv\Scripts\python.exe`. The first terminal shows each request the Agent makes. Both options send the same passages to the model, and each run records which one it used under `tool_access` in `config.json`.

## Study design and results

We cleaned 499 bilingual chapters and froze a chapter split of 349 construction, 75 development, and 75 test chapters. Selection used only construction text and BNU reference IDs. It produced 73 eligible characters; a fixed random sample of ten from each of three frequency groups produced the 30 targets. The two-character pilot, 道 and 信, was kept separate.

| Method | Generation procedure | Test examples scored 2/78 | Total points /156 |
| --- | --- | ---: | ---: |
| E1 GPT-5 direct | Target character, no retrieved chapters | 61 | 128 |
| E2 Qwen direct | Target character, no retrieved chapters | 55 | 123 |
| E3 Qwen fixed retrieval | First eight matching construction chapters, one model call | 59 | 130 |
| E4 Qwen Agent | Four initial chapters, optional search, at most one revision | 54 | 120 |

The test set contains 78 sampled occurrences across 28 characters. 舉 and 多 have no test occurrence, so their test coverage is not applicable. We jointly wrote each contextual reference meaning before scoring the generated entries. A score of 2 means clear coverage, 1 means partial or overly broad coverage, and 0 means missing or wrong coverage. The scores measure coverage of these examples, not the correctness of every proposed sense or citation. E3 has the highest total points; E1 has the most score-2 examples.

The Agent saves each request, response, search choice, retrieved chapter ID, revision, and final entry. The saved main experiment called its two corpus tools as Python functions. The same tools are available over HTTP at `/api/tools/search_corpus` and `/api/tools/get_passages`, and the Agent can use them there with `--tools-api`.

## Script guide

The saved data and results are already included. **To browse them, run only `run_ui.py`.** The other scripts are for reproducing a stage of the experiment or creating a new run. They are listed below in workflow order.

| Script in `scripts/` | What it does |
| --- | --- |
| `clean_analects.py` | Cleans the supplied bilingual text and creates aligned chapters and a cleaning log. |
| `split_data.py` | Creates the frozen construction, development, and test chapter split. Do not change the supplied split when comparing the saved runs. |
| `select_main_targets.py` | Applies the 73-to-30 selection rule and saves the candidate list, target list, and selection record. |
| `run_vercel_gpt5_direct.py` | Generates E1 entries with GPT-5 through Vercel AI Gateway. Requires an API key. |
| `run_qwen_direct.py` | Generates E2 entries with local Qwen and no retrieved passages. |
| `run_qwen_fixed_retrieval.py` | Generates E3 entries with local Qwen after retrieving the first eight matching construction chapters. |
| `run_qwen_agent.py` | Generates E4 entries. Qwen may choose further chapters and revise once; the script saves its trace. |
| `prepare_evaluation.py` | Finds target occurrences and prepares example and BNU candidate CSVs for human reference annotation. It does not write the answers. |
| `prepare_scoring.py` | Joins completed reference annotations with a saved lexicon to make a human scoring CSV. It does not assign scores. |
| `summarize_scores.py` | Calculates the comparison tables from completed human scoring CSVs. |
| `build_post_test_lexicon.py` | Applies recorded human corrections to a separate E3 display lexicon after testing. |
| `run_ui.py` | Opens the local web interface and read-only API for saved results. |
| `experiment_paths.py` | Shares experiment names and paths across scripts and the interface. It is not run directly. |

## Reproduce the four generation methods

The selected outputs are already included. Rerunning creates **new** directories and does not change the evaluated entries. Use `.venv/bin/python` below on macOS/Linux, or `.\.venv\Scripts\python.exe` on Windows. The three Qwen runs require Ollama with `qwen3:8b` and use the same requested context size.

```bash
.venv/bin/python scripts/run_qwen_direct.py --targets data/splits/target_words_main_30.json --num-ctx 16384
.venv/bin/python scripts/run_qwen_fixed_retrieval.py --targets data/splits/target_words_main_30.json --num-ctx 16384
.venv/bin/python scripts/run_qwen_agent.py --targets data/splits/target_words_main_30.json --max-revisions 1 --num-ctx 16384
```

E1 uses Vercel AI Gateway with the requested model `openai/gpt-5` and upstream provider restricted to Azure. Set `AI_GATEWAY_API_KEY` in your terminal environment before running this command. It needs a provider account with access and may incur a charge. Never put the key in the repository.

```bash
.venv/bin/python scripts/run_vercel_gpt5_direct.py --targets data/splits/target_words_main_30.json
```

Each new output needs a new human review. The scripts do not assign semantic scores automatically. The saved four-method comparison is in `evaluation/main_30_chars/test/comparison.csv`, with the completed scoring sheets beside it.

## Find the selected artifacts

| Location | Contents |
| --- | --- |
| `data/raw/` | Supplied bilingual text and BNU reference workbook |
| `data/processed/`, `data/splits/` | Cleaned chapters, frozen split, and target list |
| `evaluation/main_30_chars/selection/` | Candidate list and selection manifest |
| `evaluation/main_30_chars/test/` | Test examples, reference meanings, four human scoring sheets, and comparisons |
| `evaluation/pilot_2_chars/` | Two-character development and test records |
| `outputs/` | Saved model entries, configurations, requests, responses, and Agent traces |
| `outputs/post_test_curated_e3/curation_v1/` | Separate human-edited display lexicon; no independent held-out score |
| `scripts/` | Preparation, generation, evaluation, and interface commands; see the script guide above |
| `web/` | Web page and read-only local API used by `run_ui.py` |

The main comparison uses these saved run IDs. Keep them if you remove other trial outputs.

| Method | Selected run ID |
| --- | --- |
| E1 | `20261228T163648_592881Z` |
| E2 | `20261225T160701_324434Z` |
| E3 | `20261225T161329_218391Z` |
| E4 | `20261225T165648_928771Z` |

The post-test human-edited E3 lexicon is for demonstration. It was changed after reviewing test errors and is not part of the four-method test comparison. The accompanying group report explains the sampling, development decisions, errors, and limitations in detail.

## Sources

- *The Analects*, translated by James Legge, [Project Gutenberg ebook 4094](https://www.gutenberg.org/ebooks/4094).
- Beijing Normal University, *Ancient Chinese Corpus with Word Sense Annotation*. The supplied workbook is in `data/raw/` and was used for selection metadata and human reference review, not given to the generation models.
