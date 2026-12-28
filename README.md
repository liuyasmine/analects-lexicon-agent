# Analects Lexicon Agent

**Classical Chinese–English lexicon construction from *The Analects***

## Table of contents

1. [Introduction](#introduction)
2. [Simple pipeline](#simple-pipeline)
3. [Data and target selection](#data-and-target-selection)
4. [Experimental design](#experimental-design)
5. [Annotated file guide](#annotated-file-guide)
6. [Setup](#setup)
7. [Run the four main methods](#run-the-four-main-methods)
8. [Human evaluation](#human-evaluation)
9. [Open the read-only interface](#open-the-read-only-interface)
10. [Which Markdown documents should I read?](#which-markdown-documents-should-i-read)

## Introduction

This project investigates how an agent can construct a persistent bilingual lexical resource from Classical Chinese text and an existing English translation. It focuses on *The Analects* and a fixed sample of 30 target characters. Each generated entry contains sense definitions in modern Chinese and English. The retrieval-and-revision Agent also records the source passages associated with its proposed senses.

The central question is whether providing textual evidence and allowing the model to select additional contexts and revise its draft improves the resulting lexicon's coverage of held-out usages. We compare GPT-5 direct generation with three Qwen procedures: direct generation, fixed retrieval and an Agent with at most one revision. No model is trained or fine-tuned.

Generated entries are saved in JSONL, together with the requests, responses, settings and, for the Agent, a retrieval and revision trace. A local English/Chinese interface lets users inspect saved entries, consult construction-set passages and review the recorded process. Human evaluation is carried out separately in CSV files. Generated entries and valid chapter IDs are not automatically treated as human-verified lexical knowledge.

This is a small, domain-specific case study. The selected characters are potentially polysemous according to reference metadata; the project does not assume that each one has two independently confirmed senses in *The Analects*, or that the sample represents Classical Chinese as a whole.

## Simple pipeline

```text
Raw bilingual Analects text
    -> Clean and align 499 chapter pairs
    -> Freeze the chapter split: 349 construction / 75 development / 75 test

Construction Chinese + reference IDs/forms only
    -> Filter eligible characters: 73 candidates
    -> Rank by chapter frequency; form groups of 24 / 24 / 25
    -> Sample 10 per group with seed 42: 30 fixed targets

30 targets
    -> E1 GPT-5 direct          -> saved lexicon
    -> E2 Qwen direct          -> saved lexicon
    -> E3 Qwen fixed retrieval -> saved lexicon
    -> E4 Qwen Agent, <=1 revision -> saved lexicon + trace
       Only E3 and E4 receive construction-set passages.

75 test chapters + the fixed targets
    -> 253 target occurrences
    -> Sample up to 3 per target: 78 examples across 28 targets
    -> Independently establish human reference meanings

Saved lexicons + the same human reference examples
    -> Human coverage scores: 0 / 1 / 2
    -> Overall and per-character comparison + error analysis

Saved lexicons + construction passages -> read-only web demonstration
```

The generation and reference-annotation branches are separate. Researchers can prepare reference meanings while model runs are in progress, without consulting generated entries. The web interface can display saved results before evaluation is complete; it does not generate entries or fill scores. This pipeline is a workflow overview, not an automatic script that launches all models.

**For the current project copy, cleaning, splitting, target selection, three Qwen runs and the 78-example human evaluation have been completed.** The post-test human-curated E3 lexicon is kept separately from the original held-out comparison. Do not rerun data preparation or model generation merely to display the saved results.

## Data and target selection

### Resources and frozen split

| Resource | Role |
|---|---|
| `data/raw/pg4094.txt` | Supplied bilingual *Analects* text with James Legge's English translation; [Project Gutenberg #4094](https://www.gutenberg.org/ebooks/4094) |
| `data/raw/1113_icip_ancient_chinese_annotation_corpus.xlsx` | Supplied reference workbook, called the BNU reference in this repository; used for selection metadata and human review |
| `data/processed/parallel_passages.jsonl` | 499 cleaned chapter pairs, preserving source wording and provenance |
| `data/splits/discovery.jsonl` | 349 construction chapters; the only corpus available to retrieval methods |
| `data/splits/dev.jsonl` | 75 development chapters; used in the earlier pilot to compare procedure settings |
| `data/splits/test.jsonl` | 75 held-out chapters for final occurrence-level evaluation |

The split unit is a complete short chapter, such as `LY01.01`, with its Chinese text and paired English translation. The original seed-42 split groups identical full chapters and assigns 13 previously inspected pilot chapters, and any identical copies, to construction. It also reserves minimum development/test coverage for 道 and 信. This existing assignment is retained for the main study; it is not stratified by sense. Partial quotations and semantic near-duplicates were not exhaustively identified. See [METHODS](docs/METHODS.md) for the full split procedure.

Chapter alignment is structural, not verified word alignment. The workbook includes usages outside *The Analects*, so its complete inventory is not an Analects-specific gold dictionary. Reference glosses, human annotations and dev/test text are not given to the construction models. Pretraining exposure to *The Analects* cannot be excluded.

### The fixed 73-to-30 selection rule

The implemented procedure is in `scripts/select_main_targets.py`:

1. **Start from construction Chinese only.** Enumerate Han characters in the 349 construction chapters, using the script's CJK range U+3400–U+9FFF. Do not read development/test text, English translations or model scores for selection.
2. **Normalize for counting and lookup.** Remove section labels and parenthetical notes for counting only; apply OpenCC `t2s` character by character. Strip trailing numeric reading labels from reference headwords. The original corpus text is not rewritten. Exclude the earlier pilot characters 道 and 信.
3. **Apply two eligibility conditions.** A normalized character must occur in at least **eight distinct construction chapters** and have at least **two distinct reference `(word_id, sense_id)` pairs**. Repetition within one chapter contributes only one chapter to the frequency. These identifiers indicate potential polysemy; they do not prove semantic distinctness or Analects-specific coverage.
4. **Retain the resulting pool.** With the supplied data and rules, filtering yields **73 candidates**. This number was an observed result, not a quota filled by adding or removing characters. The current reproduction script checks that the pool still contains 73 characters, so changed inputs or normalization do not silently produce a different experiment.
5. **Rank and divide.** Sort by normalized construction chapter frequency descending, then normalized Unicode character ascending. Use ranks **1–24**, **25–48** and **49–73** as three frequency groups, containing 24, 24 and 25 characters. Frequency ties can cross the rank boundaries.
6. **Sample ten per group.** Use one Python `random.Random(42)` generator and call `sample(group, 10)` in higher-, middle-, then lower-frequency order. Sampling is without replacement. Present the final 30 in candidate-rank order; do not replace targets after seeing test availability or model performance.

For each normalized character, the output uses the actual source form occurring in the most construction chapters, with Unicode tie-breaking. `candidates.csv` preserves all source and reference variants. The input hashes, software versions, reference-form mappings and selected targets are stored in the selection manifest.

**Why eight chapters?** It is a pragmatic minimum-material threshold chosen in relation to the existing budget of at most eight full retrieved chapters. It was not established as an optimal threshold through systematic comparison. Eligibility does not guarantee eight examples of different senses.

The fixed rule was introduced after an earlier qualitative exploration; it is a revised protocol, not an original preregistration. Selection uses reference IDs and forms, not AI judgments, reference definitions or test scores. Reproduction requires the same inputs, normalization, sorting, group order and random generator sequence—not the seed alone.

The current target list is:

```text
而 君 與 問 知 言 仁 得 下 後
欲 諸 居 德 過 使 非 生 上 師
直 中 將 朝 疾 亡 舉 多 忠 說
```

These are 30 target **characters**, not thirty independently verified polysemous lexemes. The original two-character pilot is kept separately.

## Experimental design

### Four main methods

All methods use the same fixed target list and produce saved bilingual lexical entries. E1 and E2 share the direct-generation messages and entry schema. E3 receives fixed corpus context; E4 additionally makes retrieval choices and records per-sense citations.

| ID | Method | Information and procedure | Regular model calls per target (maximum) |
|---|---|---|---:|
| E1 | GPT-5 Direct Generation | Target character and Analects scope; no retrieved examples | 1 |
| E2 | Qwen Direct Generation | The same direct-generation task; no retrieved examples | 1 |
| E3 | Qwen Fixed Retrieval | Exact-character matches in construction, sorted by chapter ID; first up to eight full Chinese–English pairs, followed by one generation call | 1 |
| E4 | Qwen Agent — Up to 1 Revision | First four matching pairs and short previews of other matches; draft an entry, optionally select up to four additional chapters, then revise once | 2 |

In informal descriptions, E3 is “one round”: retrieve once and generate once. E4 is “up to two rounds”: an initial draft followed by at most **one revision**. The Agent may stop early. Across E4's calls, it receives at most eight unique full chapter pairs, including the initial four. Candidate previews are additional information, and are not accepted as final citation evidence unless the full chapter is fetched.

The comparisons address different questions:

- **E1 versus E2:** how the two models perform on the direct-generation task.
- **E2 versus E3:** what changes when Qwen receives construction examples.
- **E3 versus E4:** what changes with the overall model-selected retrieval and revision procedure. This is not a perfectly equal-information comparison, because E4 also sees previews.

The main comparison uses the same requested context window of **16,384 tokens** for E2, E3 and E4. All three use local `qwen3:8b` through Ollama with temperature 0, seed 42, `think=false` and a generation limit of 2,048 tokens per call. The scripts default to 4,096 tokens, so include `--num-ctx 16384` in each command. E1 uses separate provider settings.

The earlier E2 and E3 runs used 4,096 tokens. At that setting, E4 stopped on 而 after reaching the output limit. The first request included four full chapters and 128 previews. A single-character retry at 16,384 completed two calls and saved three proposed senses. This trial established a working setting for 而. We did not test the minimum window size. The full comparison uses new 30-character runs at the shared setting.

Vercel and Azure are alternative provider routes to **the same E1 baseline**, not separate experimental conditions. A configured runner or a pending UI card is not a completed GPT result.

### Human evaluation

Search the frozen test split for the selected source forms, preserving the original chapter, English context, character offset and occurrence ID. The supplied preparation found **253 occurrences**; sampling at most three per target with seed 42 produced **78 reference examples across 28 characters**. 舉 and 多 have no test occurrences. They remain generation targets with unavailable test coverage, not zero scores, and are not replaced.

Researchers establish each reference meaning independently of the generated entries, using the original context, Legge's translation and suitable reference candidates. The intended procedure is joint consensus, following the pilot; no independent double-annotation agreement is claimed. Each generated lexicon is then compared with the same reviewed examples:

| Score | Meaning |
|---:|---|
| 2 | Accurate and sufficiently specific coverage of the occurrence's meaning |
| 1 | Partly correct or overly broad coverage |
| 0 | Wrong or absent coverage |

The primary measure is **score-2 occurrences / scored occurrences**, with the denominator and per-character results reported. Ordinal points are supplementary. Missing scores are unfinished work, not zeros; the summary script requires completed scores on matching reference examples. This evaluates occurrence coverage, not the correctness of every generated sense or the semantic support of every citation. The latter require the separate optional resource-review sheets.

### Historical two-revision pilot

The supplied project already contained a two-revision 道/信 development trial. It is not a fifth main method and does not need to be rerun on the 30 targets. Its results, traces and human scores remain unchanged, and the pilot UI has a separate historical-record section. The Agent runner rejects a two-revision run on the main target list. See [PILOT_HISTORY](docs/archive/PILOT_HISTORY.md) for actual calls and stopping reasons.

## Annotated file guide

### Source data, scripts, interface and documentation

```text
analects-lexicon-agent-main/
├── README.md                      # Project introduction, design, workflow and commands
├── requirements.txt               # Dependencies for data preparation and the local interface
├── data/
│   ├── raw/
│   │   ├── pg4094.txt             # Original supplied Gutenberg bilingual Analects text
│   │   └── 1113_icip_ancient_chinese_annotation_corpus.xlsx
│   │                              # Original reference workbook; keep its source filename
│   ├── processed/
│   │   ├── parallel_passages.jsonl # 499 aligned chapter pairs with IDs and provenance
│   │   ├── analects_aligned.txt   # Human-readable version of the aligned chapters
│   │   └── cleaning_report.json   # Cleaning decisions, label repairs, counts and limitations
│   └── splits/
│       ├── discovery.jsonl        # 349 construction chapters for retrieval
│       ├── dev.jsonl              # 75 development chapters
│       ├── test.jsonl             # 75 held-out test chapters
│       ├── splits.json            # Frozen assignment, seed, source hash and duplicate groups
│       ├── target_words_main_30.json # Current 30 targets; no sense definitions
│       └── target_words_pilot_2.json # Preserved 道/信 pilot targets
├── scripts/
│   ├── clean_analects.py          # Reassemble the supplied bilingual TXT and record repairs
│   ├── split_data.py              # Create the original deterministic chapter split; already frozen
│   ├── select_main_targets.py     # Reproduce the fixed 73-to-30 selection protocol
│   ├── experiment_paths.py        # E1–E4 IDs, experiment names and historical-name compatibility
│   ├── run_vercel_gpt5_direct.py  # E1 through Vercel AI Gateway; explicit targets/key required
│   ├── run_azure_gpt5_direct.py   # Alternative provider route for E1, not another method
│   ├── run_qwen_direct.py         # E2: Qwen without corpus examples
│   ├── run_qwen_fixed_retrieval.py # E3: one fixed retrieval and one generation call
│   ├── run_qwen_agent.py          # E4: model-selected extra contexts and at most one revision
│   ├── prepare_evaluation.py      # Prepare reference-annotation CSV and BNU candidate rows
│   ├── prepare_scoring.py         # Join real generated entries with human reference meanings
│   ├── prepare_resource_review.py # Optional sense-correctness and citation-support review sheets
│   ├── summarize_scores.py        # Summarize completed human scores overall and per character
│   ├── build_post_test_lexicon.py  # Build the separate human-curated E3 resource
│   └── run_ui.py                  # Start the read-only local UI/API; choose a free port and open browser
├── web/
│   ├── __init__.py                # Python package marker
│   ├── server.py                  # FastAPI routes and static-page serving
│   ├── store.py                   # Read saved runs and construction passages; no model calls
│   └── static/
│       ├── index.html             # Page structure and English fallback labels
│       ├── style.css              # Desktop/mobile layout and visual styling
│       └── app.js                 # Lookup, E1–E4 controls, Chinese/English views and trace rendering
└── docs/
    ├── METHODS.md                # Detailed implemented methods, scoring and limitations
    ├── REPORT.md                 # Group-report working draft and remaining deliverables
    ├── PROVIDERS.md              # GPT-5 provider environment variables and commands
    └── archive/                  # Historical notes, including UI, naming and pilot details
```

`discovery` is the code's name for the construction split. `dev` in `data/splits/` means the corpus development split. JSONL means one JSON record per line; the target-list field is historically named `words` even though the current sampling unit is a character.

### Which Python files do I actually need?

The remaining Python files support generation, human evaluation, preparation/reproduction and the interface. A command-line entry point does not have to be imported by another file to be useful; several scripts also share helpers with other commands.

| Category | Files | How they are used |
|---|---|---|
| Main generation | `run_vercel_gpt5_direct.py`, `run_qwen_direct.py`, `run_qwen_fixed_retrieval.py`, `run_qwen_agent.py` | E1–E4; run each needed condition separately |
| Main evaluation | `prepare_evaluation.py`, `prepare_scoring.py`, `summarize_scores.py` | Prepare reference/scoring sheets and summarize human judgments |
| Post-test curation | `build_post_test_lexicon.py` | Build a separate human-curated E3 resource from the completed review sheet |
| Interface and shared code | `run_ui.py`, `experiment_paths.py`, `web/__init__.py`, `web/server.py`, `web/store.py` | Start the interface, identify methods and read saved artifacts |
| Preparation/reproduction | `clean_analects.py`, `split_data.py`, `select_main_targets.py` | Retained to document and reproduce the supplied data; not repeated for routine model runs |
| Optional review | `prepare_resource_review.py` | Prepare separate Agent sense/citation review sheets if that evaluation is undertaken |
| Alternative E1 route | `run_azure_gpt5_direct.py` | Azure alternative to the selected Vercel route; not an extra method |

### Selection, reference annotations and human scores

```text
evaluation/
├── main_30_chars/
│   ├── selection/
│   │   ├── candidates.csv         # All 73 eligible characters, ranks, variants and selection flags
│   │   ├── manifest.json          # Sampling rule, inputs, software versions and reference mappings
│   │   └── METHOD.md              # Short selection-protocol explanation
│   ├── test/
│       ├── README.md              # Instructions for reference annotation and coverage scoring
│       ├── test_occurrences.csv   # All 253 target occurrences in the test split
│       ├── reference_annotations.csv # 78 selected occurrences with jointly reviewed meanings
│       ├── bnu_candidate_senses.csv # Original reference candidates and source-row pointers
│       ├── manifest.json          # Frozen sample IDs, source hashes and preparation metadata
│       ├── scoring_qwen_direct.csv # Completed E2 human scores
│       ├── scoring_qwen_fixed_retrieval.csv # Completed E3 human scores
│       ├── scoring_qwen_agent_1rev.csv # Completed E4 human scores
│       ├── comparison.csv        # Overall E2/E3/E4 score summary
│       └── comparison_by_word.csv # Per-character score summary
│   └── post_test/
│       ├── candidate_review.csv  # Joint decisions on E3 test scores of 0 or 1
│       ├── manifest.json         # Input hashes and review provenance
│       └── README.md             # Post-test curation procedure and limitations
└── pilot_2_chars/
    ├── dev/
    │   ├── dev_occurrences.csv    # Pilot development occurrences
    │   ├── reference_annotations.csv # Pilot development reference meanings
    │   ├── bnu_candidate_senses.csv # Pilot reference candidates and row pointers
    │   ├── manifest.json          # Pilot development inputs and provenance
    │   ├── scoring_qwen_direct.csv # Preserved direct-generation occurrence scores
    │   ├── scoring_qwen_fixed_retrieval.csv # Preserved fixed-retrieval occurrence scores
    │   ├── scoring_qwen_agent_1rev.csv # Preserved one-revision occurrence scores
    │   ├── scoring_qwen_agent_2rev.csv # Historical two-revision occurrence scores
    │   ├── sense_review_qwen_agent_1rev.csv # Separate generated-sense review sheet
    │   ├── sense_review_qwen_agent_2rev.csv # Historical two-revision sense-review sheet
    │   ├── citation_review_qwen_agent_1rev.csv # Separate semantic citation-support review sheet
    │   └── citation_review_qwen_agent_2rev.csv # Historical two-revision citation-review sheet
    └── test/
        ├── test_occurrences.csv   # Pilot held-out occurrences
        ├── reference_annotations.csv # Pilot test reference meanings
        ├── bnu_candidate_senses.csv # Pilot reference candidates and row pointers
        ├── manifest.json          # Pilot test inputs and provenance
        ├── scoring_qwen_direct.csv # Preserved pilot test scores for E2
        ├── scoring_qwen_fixed_retrieval.csv # Preserved pilot test scores for E3
        └── scoring_qwen_agent_1rev.csv # Preserved pilot test scores for E4
```

The E2/E3/E4 scoring sheets are completed human judgments, not blank templates. E1 scoring will be prepared from a real GPT-5 run when available; no GPT-5 answer or score is prefilled. The scoring command below is an example for creating a new sheet and does not need to be rerun for the completed Qwen results.

### Generated model runs

Each run has a new timestamped directory. The following path patterns describe repeated artifacts; an existing directory can be incomplete after an interrupted run.

| Path or filename pattern | Purpose |
|---|---|
| `outputs/gpt5_direct/<run_id>/` | Created by a real E1 run through the selected provider |
| `outputs/qwen_direct/<run_id>/` | E2 runs |
| `outputs/qwen_fixed_retrieval/<run_id>/` | E3 runs |
| `outputs/qwen_agent/<run_id>/` | E4 runs and preserved historical pilot attempts |
| `outputs/post_test_curated_e3/curation_v1/` | Separate, partially human-curated E3 lexicon and change log; no independent test score |
| `config.json` | Requested targets, model/provider metadata and generation settings |
| `lexicon.jsonl` | Saved entries with Chinese/English definitions and original review status |
| `NN_request.json`, `NN_response.json` | Exact request and raw response for one target |
| `NN_retrieval.json` | E3's selected construction chapters |
| `NN_stepS_request.json`, `NN_stepS_response.json` | Agent request/response for step S of target NN |
| `NN_stepS_decision.json` | Parsed draft senses, requested chapter IDs and brief decision note |
| `NN_trace.json` | Actual calls, fetched/viewed IDs, timings, token counts and stopping reason |

`NN` indexes targets within the run; `S=0` is the initial draft. A saved record is not a correctness judgment. The catalogue's `complete_entries` status means all planned target entries are present, not that every sense is correct. Keep run selection independent of test scores.

### Archived process records

These files are retained in `docs/archive/` in their original wording. Use current commands from this README, because archived paths or settings can be obsolete.

| File | Purpose |
|---|---|
| `README.md` | Index to the historical documents |
| `README_pilot_original.md` | Earlier project overview and pilot-stage status |
| `RUN_QWEN.md` | Original direct-generation setup and prompt translation |
| `RUN_FIXED_RETRIEVAL.md` | Original fixed-retrieval design and pilot run |
| `RUN_AGENT.md` | Agent design, failed attempts, corrections and development comparisons |
| `RUN_AZURE_GPT5.md` | Earlier Azure configuration notes |
| `RUN_VERCEL_GPT5.md` | Earlier Vercel configuration notes |
| `EVALUATION_PREP.md` | Earlier reference-sheet preparation instructions |
| `TEST_EVALUATION.md` | Original two-character test protocol |
| `TEAM_HANDOFF.md` | Pilot results, interpretation and continuation notes |
| `SELECTION_RULE30.md` | Earlier documentation of the fixed sampling rule |
| `select_rule30_original.py.txt` | Original selection source matching the historical script hash |
| `UI.md` | Supporting interface/API details; current everyday commands are in this README |
| `NAMING.md` | Retained filename migration and compatibility notes |
| `PILOT_HISTORY.md` | Historical two-revision pilot evidence |

## Setup

Use Python 3.10+ and open a terminal in the project root. There is one dependency file, `requirements.txt`, covering data preparation and the local interface. Installations, model runs, data preparation and service startup are performed by the user; the commands are separate steps, not an automatically executed pipeline.

```bash
python3 -m pip install -r requirements.txt
```

| Package | Purpose |
|---|---|
| `openpyxl` | Read the supplied reference workbook |
| `opencc-python-reimplemented` | Normalize script variants for counting and lookup |
| `fastapi`, `uvicorn` | Serve the local interface and read-only tools |

The Qwen/GPT HTTP runners use Python's standard-library HTTP client; provider keys and a working Ollama/model service are separate from these Python dependencies.

Start Ollama before running E2–E4. Download the model once if it is not already installed on that computer:

```bash
ollama pull qwen3:8b
```

## Run the four main methods

Run only the needed command, one method at a time. The completed 16,384-token runs for scoring are E2 (20261225T160701_324434Z), E3 (20261225T161329_218391Z) and E4 (20261225T165648_928771Z). E1 is pending. Each generation command creates a new run directory and prints its output path; retain that run ID for evaluation.

```bash
# E1 — GPT-5 direct generation; requires AI_GATEWAY_API_KEY.
python3 scripts/run_vercel_gpt5_direct.py --targets data/splits/target_words_main_30.json

# E2 — Qwen direct generation.
python3 scripts/run_qwen_direct.py --targets data/splits/target_words_main_30.json --num-ctx 16384

# E3 — Qwen generation with fixed retrieval.
python3 scripts/run_qwen_fixed_retrieval.py --targets data/splits/target_words_main_30.json --num-ctx 16384

# E4 — Qwen Agent: initial draft and at most one revision.
python3 scripts/run_qwen_agent.py --targets data/splits/target_words_main_30.json --max-revisions 1 --num-ctx 16384
```

E1 makes provider API requests and requires an account with access. See [PROVIDERS](docs/PROVIDERS.md) for environment variables and the alternative Azure route. Keep keys out of project files and saved artifacts. E2–E4 require the local Ollama service. Check `options.num_ctx` in each Qwen run’s `config.json` before scoring.

The interface reads saved run folders in `outputs/` directly. Human answers and scores belong in `evaluation/`.

### Reproducing preparation separately

The current corpus, split, targets and completed reference sheets are already supplied. The following commands are for intentional reproduction in fresh destinations, not routine model runs:

```bash
# Re-clean the supplied edition without replacing processed files.
python3 scripts/clean_analects.py --out data/reproduced/processed

# Reproduce the fixed selection using the existing frozen construction split.
python3 scripts/select_main_targets.py \
  --out evaluation/reproduced_selection \
  --targets-out data/reproduced/target_words_main_30.json

# Reproduce the main test sample into a new directory.
python3 scripts/prepare_evaluation.py \
  --split test \
  --targets data/splits/target_words_main_30.json \
  --max-per-word 3 --seed 42 \
  --out evaluation/reproduced_test
```

These destination names must be unused. `split_data.py` is the original split constructor and writes to the fixed split paths; it is deliberately not included in the continuation commands. Retain the supplied chapter assignment and target list for this experiment.

## Human evaluation

### 1. Establish the reference meanings

Complete [reference_annotations.csv](evaluation/main_30_chars/test/reference_annotations.csv) without using generated dictionary definitions as the answer key. Enter `meaning_zh`, an appropriate `bnu_sense_id` if available, and `notes_zh` where needed. Consult [BNU candidates](evaluation/main_30_chars/test/bnu_candidate_senses.csv) and retain the original occurrence IDs and source columns. Detailed instructions are in the [evaluation guide](evaluation/main_30_chars/test/README.md).

### 2. Join each real lexicon to that reference

Once the reference meanings are complete and the selected generation run has finished, replace `RUN_ID` below with the actual directory name. This example creates E2's human scoring sheet:

```bash
python3 scripts/prepare_scoring.py \
  --split test \
  --targets data/splits/target_words_main_30.json \
  --annotations evaluation/main_30_chars/test/reference_annotations.csv \
  --method qwen_direct \
  --lexicon outputs/qwen_direct/RUN_ID/lexicon.jsonl
```

Use the corresponding method label and lexicon path for each condition:

| Condition | `--method` | `--lexicon` |
|---|---|---|
| E1 | `gpt5_direct` | `outputs/gpt5_direct/RUN_ID/lexicon.jsonl` |
| E2 | `qwen_direct` | `outputs/qwen_direct/RUN_ID/lexicon.jsonl` |
| E3 | `qwen_fixed_retrieval` | `outputs/qwen_fixed_retrieval/RUN_ID/lexicon.jsonl` |
| E4 | `qwen_agent_1rev` | `outputs/qwen_agent/RUN_ID/lexicon.jsonl` with `max_revisions=1` |

The script joins source meanings and actual entries; it does not assign semantic scores. Default outputs are new `scoring_<method>.csv` files in the chosen experiment/split directory. Existing files are not overwritten; choose a new `--out` filename for an intentional additional sheet.

### 3. Score the same occurrences for every method

In each scoring CSV, reviewers enter `matching_sense_id`, `coverage_score_0_1_2`, and any relevant error notes. Use the same reviewed reference examples for E1–E4. Do not call a model on the test sentence as part of this lookup-coverage evaluation. Blank scores are not automatically converted to zeros.

### 4. Summarize completed scores

```bash
python3 scripts/summarize_scores.py \
  --scores evaluation/main_30_chars/test/scoring_qwen_direct.csv \
           evaluation/main_30_chars/test/scoring_qwen_fixed_retrieval.csv \
           evaluation/main_30_chars/test/scoring_qwen_agent_1rev.csv \
  --targets data/splits/target_words_main_30.json \
  --out evaluation/main_30_chars/test/comparison.csv
```

The saved `comparison.csv` and `comparison_by_word.csv` contain the completed E2/E3/E4 Qwen comparison. E1 GPT-5 has no completed run or score. The main 0/1/2 exact-coverage results are E2 55/78, E3 59/78 and E4 54/78; 舉 and 多 have no test occurrences and are N/A, not zero.

## Post-test human-curated resource

After freezing the comparison, the team reviewed E3's 19 test occurrences scored 0 or 1. The [review sheet and provenance](evaluation/main_30_chars/post_test/README.md) record the human decisions, including one corrected reference annotation. `scripts/build_post_test_lexicon.py` produced a separate 30-character resource at `outputs/post_test_curated_e3/curation_v1/lexicon.jsonl`. It contains three added senses, seven revised senses and three usage notes. It is labelled as partially human-curated after test in the interface and has **no independent held-out score** on the same 78 examples. The original E3 model output and E2/E3/E4 scores remain frozen.

## Open the read-only interface

The user can start the interface whenever saved entries are available:

```bash
python3 scripts/run_ui.py
```

The launcher starts at port 8000, tries the next port if occupied, and opens the default browser after startup. Use the actual address printed in the terminal. Keep that terminal open; press Ctrl+C to stop the service. `--no-browser` suppresses automatic browser opening.

English is the default interface. Select **中文** for the Chinese view (`/?lang=zh`); **English** switches back. Chinese mode initially folds English definitions and translations into expandable sections. The main page shows the four E1–E4 construction conditions and a separately labelled post-test human-curated E3 resource. The curated resource is not a fifth experimental method. Missing results are labelled pending; the two-revision setting appears only in the pilot history section. After generating more entries, use **Refresh runs** to read the saved artifacts.

The interface does not call Qwen/GPT, require a model API key or write evaluation scores. It exposes construction-only search and passage retrieval through local HTTP endpoints. API documentation is at `/docs`, with the schema at `/openapi.json`. The batch Agent retains its in-process Python tool harness; a local resource API is not a claim that the Agent was rewritten to call HTTP. Detailed endpoint notes remain in [the archived UI guide](docs/archive/UI.md); use this README for current startup and installation commands.

## Which Markdown documents should I read?

The Markdown files are documentation; Python scripts do not need them to run. Use **this README for everyday work**. The three other active documents have separate roles:

| Document | Purpose |
|---|---|
| [METHODS](docs/METHODS.md) | Detailed research procedure, provenance and methodological limits |
| [REPORT](docs/REPORT.md) | Group-report working draft, pilot results and remaining submission work |
| [PROVIDERS](docs/PROVIDERS.md) | GPT-5 account environment variables and provider commands |
| [Archive index](docs/archive/README.md) | Earlier design decisions, failures, fixes and supporting notes; consult only when needed |

The separate UI, naming and pilot-history notes were moved into `docs/archive/` after their current operational guidance was consolidated here. They are retained for traceability, not additional documents to follow before every run. The local evaluation directory's README explains its CSV fields, and selection/METHOD.md records the frozen sampling rule.

This README explains the project and its runnable workflow; it is not the finished coursework paper. The final report and conference-format paper still need to incorporate the completed main evaluation, selected run IDs, actual costs/call counts, error analysis and appropriate limitations. No GPT result, Agent improvement, verified sense-precision rate or fully reviewed dictionary is claimed solely because the code and interface are present.
