# Group report working draft

**Status:** factual methods and iteration history are available; the main-experiment human reference and scoring are not completed. This is report material, not the finished approximately ten-page group report or the required conference-format paper. Do not copy pending cells as numerical results.

## Research question

Can a bounded retrieval-and-revision procedure construct an Analects bilingual lexicon with better held-out usage coverage than direct generation or one-shot keyword retrieval, under a small full-chapter budget? The main comparison uses E1 GPT-5 direct, E2 Qwen direct, E3 Qwen fixed retrieval and E4 Qwen Agent with at most one revision. The earlier two-revision trial is reported only as development history.

The resource consists of modern-Chinese and English sense definitions stored in JSONL. The Agent's generated senses also cite retrieved chapter IDs. The work is a domain-specific resource-construction case study; it does not establish that all Classical Chinese usage is low-resource or absent from pretrained models.

## Data and final protocol

The supplied source comprises 499 Classical Chinese-James Legge chapter pairs, split into 349 construction, 75 dev and 75 test chapters. The provided BNU annotation workbook is available to researchers for reference, but not to the Agent. The final target set is the fixed `main_30_chars` sample: 73 characters passed chapter-frequency/reference-ID constraints, then three frequency-rank groups of 24/24/25 each supplied ten targets using one random generator seeded with 42. The candidate-ID condition does not establish two realized Analects senses for every selected character.

The current test template contains 78 sampled occurrences across 28 of these 30 characters. 舉 and 多 have no test occurrences and remain generation targets with unavailable test coverage. Actual procedures, tie-breaking, normalization, model settings and score definitions are documented in [METHODS.md](METHODS.md); exact inputs and IDs are in the selection and evaluation manifests.

## Iteration and process record

| Stage | What was actually done | Preserved evidence and limits |
|---|---|---|
| Source preparation | Reassembled bilingual chapters and recorded cleaning decisions | Original text, processed pairs, cleaning report and fixed split remain in `data/` |
| Two-character pilot | Ran 道/信 direct generation, fixed retrieval, and Agent settings; jointly scored reference occurrences | Original outputs, `evaluation/pilot_2_chars/dev/` and `evaluation/pilot_2_chars/test/`; do not merge pilot scores into the main experiment |
| Agent protocol corrections | Enforced requested-passage caps, provisional citations and repeated-ID handling after earlier incomplete attempts | Requests, responses and traces remain in their original run directories; details in [historical Agent notes](archive/RUN_AGENT.md) |
| Earlier 30-character exploration | Prepared a qualitative candidate list before the explicit sampling protocol | Superseded version removed from the active project and retained in an external backup; not the formal sample |
| Main-experiment target selection | Enumerated eligible characters from discovery/reference metadata and drew 10 per frequency-rank group | `evaluation/main_30_chars/selection/`; repeated runs reproduced the candidate table and selected list |
| Main experiment generation | E2, E3 and E4 each saved 30 entries at 16,384 tokens. E1 is pending. | E4 required 64 calls, including five citation corrections for 問, 知, 欲, 後 and 過. These corrections took about 126 seconds. |
| Main experiment evaluation | Blank reference and equal-example scoring templates were generated | `evaluation/main_30_chars/test/`; no automatically supplied answers or scores |

The explicit selection rule was introduced after the earlier exploratory selection, and must be described as a revised protocol rather than an original preregistration. The chapter split is inherited from the earlier pilot, whose test results were already inspected. Current target selection does not read dev/test text or scores; held-out here means excluded from the Agent's construction evidence, not that every test chapter was previously unseen by researchers or pretraining.

## Earlier two-character results

These are the existing joint-consensus pilot scores, not current 30-character results. Each pilot test method was scored on the same 25 occurrences: 17 for 道 and 8 for 信.

| Method | Score-2 test occurrences | Exact test coverage | Ordinal points / 50 |
|---|---:|---:|---:|
| Qwen direct | 12 / 25 | 48% | 35 |
| Qwen fixed retrieval | 13 / 25 | 52% | 34 |
| Qwen Agent, one revision | 13 / 25 | 52% | 34 |

The fixed-retrieval and one-revision Agent pilot have identical 0/1/2 test judgments. Their one-occurrence exact-coverage gain over direct generation does not establish a reliable Agent advantage, and their ordinal total is lower. The two-revision Agent was explored on dev, not selected using its test score. The pilot did not complete separate generated-sense correctness or citation-support reviews. Its scores therefore measure occurrence coverage only.

Source CSVs: [direct](../evaluation/pilot_2_chars/test/scoring_qwen_direct.csv), [fixed retrieval](../evaluation/pilot_2_chars/test/scoring_qwen_fixed_retrieval.csv), [Agent](../evaluation/pilot_2_chars/test/scoring_qwen_agent_1rev.csv). Pilot design and run choices are retained in [the handoff](archive/TEAM_HANDOFF.md) and [test protocol](archive/TEST_EVALUATION.md).

## Main-experiment results and analysis to complete

No main-experiment performance conclusion is written yet. After completing the independent human reference and scoring the same examples for each included method, add:

1. A comparison table with actual denominators, counts of 0/1/2, score-2 coverage and optional ordinal totals; per-character coverage goes in a companion table. Keep unavailable coverage for 舉 and 多 distinct from zero.
2. Actual selected run IDs, model digests/settings and revision counts; calls, timing and token counts should come from saved responses/traces. Do not assume E4 always used both allowed calls. The two-revision pilot is outside the main comparison.
3. Qualitative examples of accurate, broad, missing or unsupported senses, with Chinese text, the published English context and an English explanation for the reader. These examples must come from actual checked data, not illustrative invented outputs.
4. An account of how retrieval changed entries and where added revisions helped, harmed or made no change. Account for the Agent's extra previews when interpreting the whole procedure.

Unless the separate sense/citation review is completed, do not report sense precision, evidence-validity percentages or a fully verified dictionary. Joint discussion is not independent double annotation, and does not provide an inter-annotator agreement measurement.

## Submission checklist

Source: Louis Jourdain, *AI Agents: Final Project Instructions*, supplied `project_description_2026_spelll.pdf`, pp. 4-5. The table distinguishes the instructor's requirements from evidence currently available; it is not a declaration that all coursework is finished.

| Instructor requirement | Current evidence or remaining work |
|---|---|
| Task-specific dataset and criteria | Fixed sources/splits, target sample, reference forms and 0/1/2 rubric are supplied; main-experiment human annotation/scoring remains to be done |
| Evaluate GPT-5 and a smaller model | Qwen code and pilot outputs exist; add a real GPT-5 baseline and its evaluation later; no GPT result is claimed |
| Resource collection and agent-accessible tools | Discovery retrieval and structured JSONL persistence are implemented as Python functions |
| Agent implementation and comparison | Bounded retrieval/revision runners and traces exist; finish the current formal comparison |
| Track results over iterations and justify design | Pilot artifacts, correction history, selection manifests and per-run logs are preserved |
| Easy-to-use GUI or web interface | English/Chinese saved-entry browser with bilingual content and Agent-trace viewer are supplied; pending conditions are labelled and no human scores are inferred |
| Tools deployed via API or MCP | Discovery search and chapter retrieval are served through a local HTTP API with OpenAPI docs; batch Agent calls remain the original in-process Python harness, with no public deployment claimed |
| Observability: logs and traces | Exact requests, raw responses, Agent decisions and traces are saved; keep historical pilot attempts |
| Runnable code and clear instructions | Main README, dependency file, explicit target flags and run catalogue provided; validate in the final submission environment |
| Group report, about ten pages | Develop this working draft with actual final results, costs and qualitative analysis |
| Conference-level paper, six to ten pages | A separate paper in the required template is still needed; reuse verified methods/results, not a second inconsistent experiment description |

The main README documents code use; METHODS is the shared source for factual methods; this report records iteration history and analysis. A final paper should be derived from the same frozen experiment and completed assessments. The read-only local interface/API is documented in the main README, with supporting notes in docs/archive/UI.md. Provider setup, live model orchestration and any public deployment remain separate tasks; no missing results are counted as delivered.
