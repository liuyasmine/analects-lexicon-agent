# Methods: Main Experiment (30 Characters)

This document describes the implemented procedure. It does not assert that the generated senses or source alignments have all been manually verified. Historical pilot notes are in [archive](archive/README.md); current commands are in the [main README](../README.md).

## Task and resources

The task is to construct persistent Classical Chinese-English lexical entries for 30 target characters in *The Analects*. Definitions are generated in modern Chinese and English. The model outputs structured JSONL entries, and Agent entries contain cited chapter IDs. The main experiment compares GPT-5 direct generation with three local `qwen3:8b` conditions: direct generation, fixed keyword retrieval and retrieval with at most one revision. No training or fine-tuning is performed.

The supplied source is `data/raw/pg4094.txt`, a bilingual *Analects* text with James Legge's English translation from [Project Gutenberg #4094](https://www.gutenberg.org/ebooks/4094). Cleaning produces 499 chapter-level pairs in `data/processed/parallel_passages.jsonl`; the cleaning report preserves preprocessing decisions. Chapter-level alignment is structural evidence, not proof of word-level semantic alignment or of every translation's correctness.

The supplied `1113_icip_ancient_chinese_annotation_corpus.xlsx` is referred to in the project as the BNU reference. Researchers use its candidate senses and original row pointers. It includes uses beyond *The Analects*, so its complete sense inventory is not treated as an Analects-specific gold lexicon. Its definitions and human evaluation files are not given to the Agent.

## Frozen chapter split

The split unit is a short chapter such as `LY01.01`, including its complete Chinese and English texts. The 499 pairs are partitioned into 349 discovery/construction chapters, 75 development chapters and 75 test chapters, approximately 70/15/15 percent.

The original splitter groups chapters identical after removing section labels and punctuation, pins 13 previously inspected pilot chapters and their identical duplicates to discovery, and shuffles the remaining groups with seed 42. It first reserves at least four dev and six test chapters containing each pilot character, 道 and 信, then fills the size quotas without separating duplicate groups. The split is not stratified by sense. Partial quotations or semantic near-duplicates were not exhaustively detected.

The same chapter assignment is retained for the main experiment. Discovery is the only retrieval source. Dev may guide procedure choices; test is reserved for final assessment. Availability of a chapter split does not establish that the text was absent from the model's pretraining.

## Fixed target-selection protocol

The revised protocol was fixed after an earlier qualitative selection exploration; it is not represented as an original preregistration. `scripts/select_main_targets.py` reads discovery Chinese and only the word-ID, word-form and sense-ID columns of the reference sense table. It does not consult English translations, reference gloss contents, dev/test text or model scores.

1. Remove section labels and parenthetical spelling notes for counting only. Normalize individual characters with OpenCC `t2s`; preserve the source text.
2. Strip trailing numeric reading labels from reference headwords and count distinct `(word_id, sense_id)` combinations within the normalized headword. Several reference rows can share one sense ID.
3. Exclude the earlier pilot characters 道 and 信. Require at least eight different discovery chapters and at least two reference sense identifiers, producing 73 eligible normalized characters.
4. Sort by discovery chapter frequency descending, breaking ties by normalized Unicode character ascending. Assign ranks 1-24, 25-48 and 49-73 to three groups of 24, 24 and 25 characters. These are rank groups; ties can cross their boundaries.
5. Create one `random.Random(42)` generator and, in group order, call `sample(group, 10)`. Take 10 from each group without replacement. Present the selected list in its original candidate-rank order.
6. When a normalized character has multiple source forms, use the actual source form occurring in the most discovery chapters, with Unicode tie-breaking. The candidate CSV retains all source and reference forms. Every selected output form also has at least eight discovery chapters in the supplied data.

The eight-chapter threshold is a pragmatic material-availability constraint aligned with the existing eight-full-chapter retrieval ceiling. Different thresholds or retrieval ceilings were not systematically compared; eight is not claimed to be optimal. No post-selection requirement that every target exhibit two verified Analects senses is imposed. The sample therefore comprises **30 target characters with reference-indicated potential polysemy**, not 30 independently confirmed polysemous lexemes.

| Rank group | Selected source forms |
|---|---|
| Higher chapter frequency | 而、君、與、問、知、言、仁、得、下、後 |
| Middle chapter frequency | 欲、諸、居、德、過、使、非、生、上、師 |
| Lower chapter frequency | 直、中、將、朝、疾、亡、舉、多、忠、說 |

The exact pool, flags, source hashes and software versions are stored in [the candidate table](../evaluation/main_30_chars/selection/candidates.csv) and [selection manifest](../evaluation/main_30_chars/selection/manifest.json). Model runners read the separate [target list](../data/splits/target_words_main_30.json), which contains no reference definitions. To reproduce in new destinations:

```bash
python3 scripts/select_main_targets.py \
  --out evaluation/main_30_chars/selection_reproduced \
  --targets-out data/splits/target_words_main_30_reproduced.json
```

## Model conditions

The main comparison uses the same requested context window of **16,384 tokens** for E2, E3 and E4. All three use local `qwen3:8b` through Ollama with temperature 0, seed 42, `think=false` and a generation limit of 2,048 tokens per call. The scripts default to 4,096 tokens, so include `--num-ctx 16384` in each command. E1 uses separate provider settings.

The earlier E2 and E3 runs used 4,096 tokens. At that setting, E4 stopped on 而 after reaching the output limit. The first request included four full chapters and 128 previews. A single-character retry at 16,384 completed two calls and saved three proposed senses. This trial established a working setting for 而. We did not test the minimum window size. The three Qwen runs are complete at the shared setting. E4 resumed after a citation error on 問. The runner permits one correction attempt per step, in addition to the retrieval and revision budget. Five extra calls were recorded.

Run each command separately from the project root.

```bash
python3 scripts/run_qwen_direct.py --targets data/splits/target_words_main_30.json --num-ctx 16384
python3 scripts/run_qwen_fixed_retrieval.py --targets data/splits/target_words_main_30.json --num-ctx 16384
python3 scripts/run_qwen_agent.py --targets data/splits/target_words_main_30.json --max-revisions 1 --num-ctx 16384
```

Check the saved configuration, model digest and Ollama version for each run. A shared window sets the same capacity, while the actual prompts differ by method.

| Condition | Information supplied | Regular model calls per target (maximum) |
|---|---|---:|
| E1 GPT-5 Direct Generation | Target character and Analects scope; no corpus examples or retrieval | 1 |
| E2 Qwen Direct Generation | The same direct-generation messages and entry schema as E1 | 1 |
| E3 Qwen Fixed Retrieval | First up to eight matching construction chapters, sorted by chapter ID, with complete Chinese–English pairs | 1 |
| E4 Qwen Agent — Up to 1 Revision | Four initial pairs, candidate previews, model-selected extra pairs and at most one revision | 2 |

E1 is configured through Vercel AI Gateway or Azure; the provider routes are alternatives for the same condition. GPT settings and provider-reported model identity must be recorded from the actual run. The local Qwen context-window and seed settings do not describe the GPT API. No completed GPT output or score is implied by listing the planned condition.

E4 may stop early. It receives at most eight unique full chapter pairs, including the initial four, but also sees short previews of other construction matches. Therefore a comparison with E3 evaluates the overall retrieval-and-revision procedure rather than perfectly equal information or revision count alone. Actual calls, retrieved IDs and stopping reasons are recorded in traces.

The earlier two-revision setting is retained only as a 道/信 development record, not a fifth main condition. It allowed up to three model calls while retaining the eight-full-chapter ceiling. Its outputs and dev scores remain unchanged; [PILOT_HISTORY.md](archive/PILOT_HISTORY.md) distinguishes its allowed and actual revision counts.

JSON validation and chapter-ID checks establish structural validity and membership in the retrieved set. They do not prove that a passage supports the proposed sense. The Agent is prompted to check evidence and revise definitions; independent semantic verification of all saved senses is a separate task.

## Human reference and scoring

The fixed main-experiment test search yields 253 source-form occurrences. Each occurrence marks one target position in the untouched Chinese chapter and preserves the full paired English translation, chapter ID and character offset. With maximum three occurrences per target and sampling seed 42, the supplied form selects 78 occurrences across 28 targets. 舉 and 多 have no test occurrences. They remain generation targets but receive no test coverage score, rather than a score of zero. The test availability information was obtained after the target list was fixed and was not used to replace targets.

Researchers independently determine the reference meanings from source context, the Legge translation and suitable reference senses; model-generated definitions must not be used as the answer key. The intended annotation procedure is joint consensus, following the pilot. No independent double-annotation agreement is claimed. Source or meaning ambiguities must be documented and resolved consistently before scoring; examples must not be removed because a system answered them incorrectly.

Each generated lexicon is then joined to the same reviewed reference examples. Reviewers choose its matching sense ID and assign:

| Score | Definition |
|---:|---|
| 2 | Accurate and sufficiently specific coverage of the occurrence's meaning |
| 1 | Partly correct or overly broad coverage |
| 0 | Wrong or absent coverage |

Different wording can express the same meaning; exact string equality is not the criterion. The primary metric is `count(score=2) / number_of_scored_occurrences`. Report the actual denominator and counts of 0, 1 and 2, with per-character results. Ordinal total points are supplementary and are not an accuracy measure. The scripts join and summarize human judgments; they do not assign semantic scores.

Generated-sense precision and semantic citation support are distinct from occurrence coverage. Unless the optional [resource-review script](../scripts/prepare_resource_review.py) is used and its forms are completed, no rates for those properties may be reported. The pilot did not complete that optional review, and its outcomes must remain separate from the current sample.

## Local demonstration and HTTP tools

`scripts/run_ui.py` serves a read-only bilingual artifact browser and FastAPI endpoints. The UI distinguishes the main experiment from the historical two-character pilot, saved entries from pending conditions, and recorded citations from independent discovery browsing. The interface defaults to English, offers a Chinese view, displays saved bilingual definitions and renders the recorded Agent calls and draft history. Chinese mode folds English text into expandable sections; it does not change or retranslate the saved content. It neither generates entries nor assigns human verification or scores. New batch outputs become visible after refreshing the catalogue.

`search_corpus` and `get_passages` are exposed through local HTTP endpoints restricted to discovery data. The batch Agent's original in-process tool calls, prompts and budgets are unchanged; the presence of the API is not claimed to mean the existing Agent was rewired to call HTTP. See the [current interface instructions](../README.md#open-the-read-only-interface) and [supporting API notes](archive/UI.md). No public deployment or live generation feature is asserted.

## Scope and limitations

The study is a resource-constrained Analects case study, not evidence that Classical Chinese is uniformly low-resource or that the sample represents all Classical Chinese usage. Selection excludes very rare discovery characters and is conditioned on availability in the supplied reference. Character normalization, reading variants, loans and part-of-speech changes can group uses that are not strict within-lexeme polysemy. Full-chapter translation context does not provide verified word-level alignment. Findings apply to the supplied data, target-selection rule, model settings and assessed occurrences.

Results, error analyses, actual runtime/token costs and any completed GPT-5 comparison must be added from real runs and human scoring. No improvement, completed GPT result or fully verified lexicon is implied by these method descriptions.
