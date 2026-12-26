# Qwen3-8B bounded retrieval-and-revision agent

This is E4, the small agent condition. It uses the same local `qwen3:8b` model and Ollama settings as E2/E3. It reads **only** `data/splits/discovery.jsonl` and the target-word list. It never loads BNU, dev or test annotations, or dev/test chapter text. It makes no translation-model call: the English context comes from James Legge's published translation in the discovery pairs.

## Why this version was built

In the two-word dev pilot, E2 and E3 each obtained 43/50 points on the team's 25 manually scored occurrences. E3 gave more specific political senses of 道 but omitted literal road/journey uses on two dev occurrences. This observation motivated an agent that seeks *different* contexts before finalizing senses. The dev examples and their reference meanings are **not included in the agent request**. This is a dev-guided design choice; the test set remains sealed.

## Exact procedure

1. The script loads the discovery split and gives Qwen the first four full Chinese–English chapter pairs containing the target character.
2. `search_corpus(word)` returns only short Chinese previews and IDs of the other discovery chapters containing the character. The model drafts senses, cites already viewed passage IDs for each draft sense, and chooses zero to four new IDs to inspect. Choosing none stops the run.
3. If it chooses IDs, `get_passages(ids)` supplies their full Chinese–English pairs. Qwen revises the entry and cites at least one viewed discovery ID **for each final sense**. It may add, merge, or remove senses. The default allows one revision, so there are at most two model calls per word and at most eight full chapter pairs. `--max-revisions 2` enables a later ablation with up to three model calls; the eight-pair ceiling still applies.
4. The script checks IDs and JSON structure and saves the lexicon plus a trace of search results, model choices, full passage fetches, prompts, raw replies, token counts, and times. A valid ID is **not proof** that the passage semantically supports a sense; reviewers must assess that separately.

If the model requests more IDs than the budget allows, the tool uses the first permitted IDs in the model's order and records both the requested and actually fetched lists. It never gives the model more than eight full chapter pairs.

If the model requests an ID it has already viewed, or repeats an ID in one request, the tool logs and ignores it. If no novel IDs remain, the agent stops with its current entry, provided all final evidence IDs are valid. Unknown IDs outside discovery remain an error.

Intermediate drafts may mention an ID visible only in the candidate preview list. Such an ID is logged as **provisional**, removed from the draft carried into the next call unless its full passage is fetched, and never accepted as final evidence. A stopped or final entry must cite only full discovery chapters actually shown to the model.

Compared with E3, E4 can choose which extra passages to inspect and revise its draft. It also sees short Chinese candidate previews, so any improvement is the effect of this **agent procedure as a whole**, not proof that revision alone caused it. No model is trained or fine-tuned.

## Run

Start Ollama and make sure `qwen3:8b` is installed on the computer that runs the pilot. In the project directory:

```bash
python3 scripts/run_agent.py
```

This runs both target words with one allowed revision. To run one word or compare two revision rounds on dev:

```bash
python3 scripts/run_agent.py --word 道
python3 scripts/run_agent.py --max-revisions 2
```

Every run creates `outputs/qwen_agent/<run_id>/`. Do not overwrite or select a run because of test results. The output contains `config.json`, numbered `*_request.json`, `*_response.json`, `*_decision.json`, per-word `*_trace.json`, and `lexicon.jsonl`. Only treat a batch as complete when both target words and the final `Completed` line are present.

After a completed run, prepare its dev scoring sheet using the actual run directory name:

```bash
python3 scripts/prepare_dev_scoring.py \
  --lexicon outputs/qwen_agent/RUN_ID/lexicon.jsonl \
  --method qwen_agent_1rev
```

The resulting `evaluation/dev/scoring_qwen_agent_1rev.csv` is for human scoring under the same rubric as E2/E3. Review each final sense's cited discovery passage separately before claiming an evidence-validity rate. Keep the final test labels unseen while selecting `--max-revisions` or changing prompts. For a two-revision run, use a distinct method label such as `qwen_agent_2rev`.

## First pilot failure and correction

The first run (`20261223T004449_358192Z`) completed 道 but stopped on 信: Qwen requested eight new passage IDs when the prompt allowed four. The raw response and partial 道 output remain saved. The tool now enforces the four-ID cap deterministically and records any truncation in the trace. This is a protocol correction, not a change based on test or dev scores. Only 信 needs to be rerun; the two completed lexicon files can be passed together to the dev-scoring preparation script.

The completed one-revision pilot uses 道 from `20261223T004449_358192Z` and 信 from `20261223T005014_994057Z`. Each word used two Qwen calls, saw eight full discovery chapter pairs, and produced four candidate senses with per-sense passage IDs. The second 信 run again requested eight IDs; the tool fetched only the first four, as logged. Both completed outputs have valid discovery IDs. The team's 25-row dev scoring in `evaluation/dev/scoring_qwen_agent_1rev.csv` totals 43/50, exactly matching E3 row by row. **Semantic support for each cited passage has not yet been separately scored.**

After the one-revision sheet was scored, E4 tied E3 on every dev occurrence (both 43/50), so the planned two-revision ablation was started without changing the model, corpus, or prompt. Its first attempt (`20261223T010552_417712Z`) stopped on 道 because an intermediate draft cited `LY04.08` from the preview list before fetching that chapter. The raw reply is saved. The subsequent protocol correction allows such citations only as provisional draft data and keeps final evidence strict. This correction was made before any two-revision dev score was seen.

The next two-revision attempt (`20261223T010908_022924Z`) completed 道 but stopped on 信 when the second model call requested two IDs it had just viewed. The tool now treats repeated or already viewed IDs as no new retrieval and logs them. This also predates any two-revision dev score. The completed 道 entry and trace remain available; only 信 needs a fresh run.

The completed two-revision-setting pilot combines 道 from `20261223T010908_022924Z` and 信 from `20261223T011546_560610Z`. 道 made three model calls, viewed eight full chapter pairs, and stopped at the two-revision limit. 信 made two model calls, viewed six full pairs, and stopped because it requested only already viewed IDs; it **did not perform a second revision**. The tool verified all final cited IDs belong to fully fetched discovery chapters. The team completed the 25-row dev sheet `evaluation/dev/scoring_qwen_agent_2rev.csv`. This distinction between the configured maximum and actual number of revisions must be reported.

```bash
python3 scripts/prepare_dev_scoring.py \
  --lexicon outputs/qwen_agent/20261223T010908_022924Z/lexicon.jsonl \
  --lexicon outputs/qwen_agent/20261223T011546_560610Z/lexicon.jsonl \
  --method qwen_agent_2rev
```

For this exact completed pair of runs, the scoring preparation command was:

```bash
python3 scripts/prepare_dev_scoring.py \
  --lexicon outputs/qwen_agent/20261223T004449_358192Z/lexicon.jsonl \
  --lexicon outputs/qwen_agent/20261223T005014_994057Z/lexicon.jsonl \
  --method qwen_agent_1rev
```

## Completed dev comparison and remaining resource review

The team scored the same 25 dev target occurrences for all four Qwen conditions. The 0/1/2 totals tie at 43/50, but the error patterns differ:

| Condition | Score 2 | Score 1 | Score 0 | Model calls for the two completed words |
|---|---:|---:|---:|---:|
| E2 Qwen direct | 18 | 7 | 0 | 2 |
| E3 Qwen fixed retrieval | 20 | 3 | 2 | 2 |
| E4 one revision | 20 | 3 | 2 | 4 |
| E4 up to two revisions | 20 | 3 | 2 | 5 |

These are **dev ordinal scores**, not test accuracy or a claim that the Agent improves on E3. The two E4 versions received identical 0/1/2 scores on every dev occurrence. E4 one revision is the simpler Agent setting by call count. However, the occurrence scores do not evaluate unused or spurious generated senses, nor whether each cited chapter truly supports a sense. The two-revision run produced six final senses across the two words, compared with eight for one revision; review their quality before freezing a final Agent version.

`scripts/prepare_resource_review.py` exports two complementary sheets for a selected set of lexicon runs. `sense_review_*` has one row per generated sense; reviewers mark `sense_correct_0_1` as 1 only if the English and Chinese definitions are accurate, distinct, and within the Analects scope. `citation_review_*` has one row per model-cited chapter; reviewers mark `supports_sense_0_1` as 1 only if the actual Chinese context and paired English translation support that specific sense. A syntactically valid discovery ID alone does not earn 1. Record uncertain cases in notes and resolve them jointly before calculating a rate. These sheets do not use dev or test labels and are separate from occurrence coverage scoring.

The prepared one-revision sheets have 8 senses and 12 citations; the two-revision sheets have 6 senses and 8 citations. The team skipped this optional resource review because of time and compute constraints. It selected the one-revision Agent before test scoring: both Agent settings had identical dev occurrence scores, while the two-revision setting required more calls. Accordingly, the test comparison measures occurrence coverage only; it does not establish sense precision or semantic support for citations. E3's current lexicon does not contain per-sense citations, so do not claim a comparable E3 citation-validity rate without an additional documented protocol. See [TEAM_HANDOFF.md](TEAM_HANDOFF.md) for the held-out test results.
