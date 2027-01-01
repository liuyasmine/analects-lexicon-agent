# Analects Lexicon Agent

**Explore Classical Chinese from more than 2,000 years ago.** Many characters in *The Analects* are still used today, but often with different meanings. This project uses an AI agent to build a small lexicon of the text, with definitions in modern Chinese and English.

We compare four methods on the same 30 characters: GPT-5 and Qwen3-8B writing entries directly, Qwen3-8B with a fixed set of passages, and our Qwen3-8B agent, which chooses some of its own passages and can revise its draft. The repository includes the code, a web interface, the saved outputs, and our human evaluation.

**Read more:** [Paper (PDF)](Paper_Classical_Chinese_Lexicon.pdf) · [Report (PDF)](Report_Classical_Chinese_Lexicon.pdf)

**To browse the results in the web interface, you only need Python.** No API key or local model is required: see [Run the project](#run-the-project).

## Table of contents

- [Interface preview](#interface-preview)
- [Run the project](#run-the-project)
  - [Run the Agent yourself](#run-the-agent-yourself-optional)
- [How the Agent works](#how-the-agent-works)
  - [Tools and API](#tools-and-api)
- [Results](#results)
- [Repository structure](#repository-structure)
- [Reproduce the experiment](#reproduce-the-experiment)
- [Sources](#sources)

## Interface preview

Choose a character and a method, then read the entry with its source passages, in English or Chinese.

<details>
<summary><b><mark>Show interface preview</mark></b></summary>

**Choose a character**

![Home page with the welcome text and the grid of 30 characters](docs/images/home.png)

**Choose who explains the character**

![Cards for the four methods and the human-edited version](docs/images/methods.png)

**Read the entry, with the chapters it cites**

![The first two senses of 使 written by the Agent, with the cited chapters](docs/images/entry.png)

**See how the Agent worked**

![The Agent's first draft, the chapters it read, and its revision](docs/images/trace.png)

</details>

## Run the project

You need Python **3.10 or newer**. Download the repository, open a terminal in its folder, and run:

**macOS or Linux**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/run_ui.py
```

**Windows PowerShell**

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts\run_ui.py
```

Then open the address printed in the terminal, usually `http://127.0.0.1:8000`. Press Ctrl+C to stop.

### Run the Agent yourself (optional)

You can skip this step if you only want to browse the saved results. It needs Ollama and a model of about 5 GB.

**1. Install Ollama.** Download it from [ollama.com/download](https://ollama.com/download), install it, and open it. Then reopen the terminal and check that it works:

```bash
ollama --version
```

If you see `could not connect to a running Ollama instance`, open the Ollama app, or run `ollama serve` in another terminal.

**2. Download the model once.**

```bash
ollama pull qwen3:8b
```

**3. Run the Agent** for one of the 30 characters, for example 君.

macOS or Linux:

```bash
.venv/bin/python scripts/run_qwen_agent.py --word 君 --max-revisions 1 --num-ctx 16384
```

Windows PowerShell:

```powershell
.\.venv\Scripts\python.exe scripts\run_qwen_agent.py --word 君 --max-revisions 1 --num-ctx 16384
```

**👀 See your new entry.** When the terminal shows `Saved ... senses`:

1. Click **Refresh runs** at the top right of the interface.
2. Choose the same character (here 君), then **Qwen Agent**.
3. Under **Saved run**, select the **newest timestamp**.

The files are in a new folder with the same timestamp, under `outputs/qwen_agent/`.

## How the Agent works

1. **Read.** The program gives Qwen the first four chapters that contain the character, and short previews of the other matches.
2. **Draft.** Qwen writes a first entry and can ask for up to four more chapters.
3. **Revise.** If it asked for chapters, Qwen reads them and can revise its entry once.
4. **Check and save.** Each sense must cite a chapter that Qwen has read in full. The program saves the entry and every step.

### Tools and API

The Agent has two tools. Both are also available through a local HTTP API:

| Tool | What it does | API address |
| --- | --- | --- |
| `search_corpus` | Finds the construction chapters that contain a character | `GET /api/tools/search_corpus` |
| `get_passages` | Returns complete chapters in Chinese and English | `POST /api/tools/get_passages` |

**Try the API in the browser.** With `run_ui.py` running, click **Tool API** at the top right of the interface. Open `search_corpus`, click **Try it out**, enter a character such as 君, and click **Execute**.

**Let the Agent use the API (optional).** By default, the Agent calls the tools as Python functions, as in our main experiment. To use the API instead, keep `run_ui.py` running and run this in a second terminal:

```bash
.venv/bin/python scripts/run_qwen_agent.py --word 君 --max-revisions 1 --num-ctx 16384 --tools-api http://127.0.0.1:8000
```

On Windows, start the command with `.\.venv\Scripts\python.exe`. If `run_ui.py` prints a different address, use that one. Both options send the same passages to the model.
## Results

We tested the four methods on 78 occurrences of 28 characters. The other two do not occur in the test chapters.

| Method | How it writes an entry | Fully covered (of 78) | Points (of 156) |
| --- | --- | ---: | ---: |
| E1 GPT-5 direct | From memory, no chapters | **61** | 128 |
| E2 Qwen direct | From memory, no chapters | 55 | 123 |
| E3 Qwen fixed retrieval | Reads the first eight matching chapters | 59 | **130** |
| E4 Qwen Agent | Reads four chapters, can choose up to four more and revise once | 54 | 120 |

Each example receives 2 points for clear coverage, 1 for partial coverage, and 0 if the meaning is missing or wrong. The two authors scored the entries together. The accompanying report explains the method, the errors, and the limitations.

## Repository structure

```text
analects-lexicon-agent/
├── README.md
├── Paper_Classical_Chinese_Lexicon.pdf
├── Report_Classical_Chinese_Lexicon.pdf
├── requirements.txt            # Python packages
├── data/
│   ├── raw/                    # Bilingual Analects and BNU workbook
│   ├── processed/              # Cleaned and aligned chapters
│   └── splits/                 # Chapter split and the 30 characters
├── scripts/                    # Prepare data, run the methods, open the interface
├── web/                        # Web interface and local API
├── outputs/                    # Saved entries, requests, and responses
│   ├── gpt5_direct/            # E1
│   ├── qwen_direct/            # E2
│   ├── qwen_fixed_retrieval/   # E3
│   ├── qwen_agent/             # E4, with the Agent's records
│   └── post_test_curated_e3/   # Human-edited version of E3
├── evaluation/
│   ├── main_30_chars/
│   │   ├── selection/          # How the 30 characters were chosen
│   │   ├── test/               # Test examples, reference meanings, and scores
│   │   └── post_test/          # Review used for the human-edited version
│   └── pilot_2_chars/          # Early trial with 道 and 信
└── docs/images/                # Screenshots for this README
```

<details>
<summary><b>Show what each script does</b></summary>

To browse the saved results, run only `run_ui.py`. The other scripts reproduce one stage of the experiment. They are listed in workflow order.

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

</details>

<details>
<summary><b>Show the run IDs used in the paper and report</b></summary>

`outputs/` also contains earlier trials. The main comparison uses only these runs:

| Method | Run ID |
| --- | --- |
| E1 | `20261228T163648_592881Z` |
| E2 | `20261225T160701_324434Z` |
| E3 | `20261225T161329_218391Z` |
| E4 | `20261225T165648_928771Z` |

</details>

## Reproduce the experiment

<details>
<summary><b>Show the commands for all four methods</b></summary>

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

</details>

## Sources

- *The Analects*, translated by James Legge, [Project Gutenberg ebook 4094](https://www.gutenberg.org/ebooks/4094).
- Beijing Normal University, *Ancient Chinese Corpus with Word Sense Annotation*. The supplied workbook is in `data/raw/` and was used for selection metadata and human reference review, not given to the generation models.
