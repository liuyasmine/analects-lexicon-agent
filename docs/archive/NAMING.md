# Experiment Names and File Organisation

The project is **Analects Lexicon Agent: Classical Chinese–English Lexicon Construction**. The local demonstration is titled **Classical Chinese–English Lexicon · The Analects**. English is the default interface language, with a Chinese page available through the language switch; current documentation remains in English; source texts, saved model outputs and human annotations retain their original language.

## Experiments

| Display name | Directory / experiment ID | Target list |
|---|---|---|
| Main Experiment (30 Characters) | `main_30_chars` | `data/splits/target_words_main_30.json` |
| Pilot Experiment (2 Characters: 道, 信) | `pilot_2_chars` | `data/splits/target_words_pilot_2.json` |

The main targets are single characters with reference-indicated potential polysemy, not thirty independently verified polysemous lexemes. The pilot and main results are reported separately.

## Construction methods

| Display name | Stable method ID | Runner |
|---|---|---|
| E1 GPT-5 Direct Generation | `gpt5_direct` | `scripts/run_vercel_gpt5_direct.py` (or the Azure alternative) |
| E2 Qwen Direct Generation | `qwen_direct` | `scripts/run_qwen_direct.py` |
| E3 Qwen Fixed Retrieval | `qwen_fixed_retrieval` | `scripts/run_qwen_fixed_retrieval.py` |
| E4 Qwen Agent — Up to 1 Revision | `qwen_agent_1rev` | `scripts/run_qwen_agent.py --max-revisions 1` |

The main comparison contains these four conditions. In earlier informal descriptions, “one retrieval round” refers to E3, while “two rounds” refers to E4's initial draft plus one possible revision. It does not mean two revisions.

`qwen_agent_2rev` is historical pilot material only. Its earlier outputs and scores are preserved; the pilot page lists it in a separate history section, and it is not offered in the main experiment. The revision count is an upper bound: some historical pilot targets stopped early. See [PILOT_HISTORY.md](PILOT_HISTORY.md).

## Migration from earlier names

| Earlier path/name | Current path/name |
|---|---|
| `evaluation/rule30/` | `evaluation/main_30_chars/` |
| `evaluation/dev/` | `evaluation/pilot_2_chars/dev/` |
| `evaluation/pilot/` | `evaluation/pilot_2_chars/test/` |
| `target_words_rule30.json` | `target_words_main_30.json` |
| `target_words.json` | `target_words_pilot_2.json` |
| `select_rule30.py` | `select_main_targets.py` |
| `run_direct.py` | `run_qwen_direct.py` |
| `run_fixed_retrieval.py` | `run_qwen_fixed_retrieval.py` |
| `run_agent.py` | `run_qwen_agent.py` |
| `prepare_dev_scoring.py` | `prepare_scoring.py` |
| `annotations.csv` | `reference_annotations.csv` |

Evaluation CSV files were moved or renamed without rewriting their contents. Existing run directories, requests, responses, decisions, configurations and traces remain byte-for-byte unchanged. The run catalogue is a derived index and can be regenerated.

The target-list `stage` fields now use the current experiment IDs. The selected character lists and their order are unchanged. Evaluation manifests record the new target-file hashes alongside the earlier hashes in `naming_migration`; chapter files, sampled occurrence IDs and judgments are unchanged.

The original selection protocol ID, `rule30_v1`, remains in the selection manifest because the sampling rule has not changed. Its original `script_sha256` matches the source preserved as `docs/archive/select_rule30_original.py.txt`. The current `select_main_targets.py` uses the same sampling procedure with the new paths and English messages.

Historical documents and run configurations retain earlier names as provenance. The run index and web application recognize both historical and current target filenames. The API also accepts the earlier experiment aliases `rule30` and `pilot`, while its current catalogue uses `main_30_chars` and `pilot_2_chars`.

## Other files

`reference_annotations.csv` stores occurrence-level human meanings. `scoring_<method>.csv` stores the comparison of generated entries against those meanings. Files ending in `_template.csv` are layout previews. `sense_review_*` and `citation_review_*` assess generated senses and citation support separately.

`manifest.json` stores provenance for its containing directory. The split names `discovery`, `dev` and `test` are retained in the data schema; documentation calls discovery the **construction set**. Raw source filenames are retained to support provenance.
