# Historical Two-Revision Pilot

The main experiment has four conditions: **E1 GPT-5 direct**, **E2 Qwen direct**, **E3 Qwen fixed retrieval** and **E4 Qwen Agent with at most one revision**. The two-revision Qwen setting is retained only as a historical development trial. It is not a fifth main condition and does not need to be rerun on the 30 targets.

## Existing run evidence

The supplied project already contained the following completed target records under the two-revision setting:

| Target | Run directory | Maximum revisions | Actual model calls | Actual revisions | Stop reason |
|---|---|---:|---:|---:|---|
| 道 | `outputs/qwen_agent/20261223T010908_022924Z/` | 2 | 3 | 2 | Revision limit reached |
| 信 | `outputs/qwen_agent/20261223T011546_560610Z/` | 2 | 2 | 1 | No novel passage requested |

The configured maximum is not the actual revision count. In particular, 信 stopped early. The earlier partial attempts, raw requests, responses, decisions and traces remain in their original output directories.

The associated development scoring CSV is `evaluation/pilot_2_chars/dev/scoring_qwen_agent_2rev.csv`. The supplied development scores for the one- and two-revision settings match occurrence by occurrence. The original pilot therefore used the one-revision setting for the held-out comparison. These occurrence scores do not establish that every generated sense or citation is correct.

## Presentation in the current project

- The main page has exactly the four E1–E4 method tabs.
- Selecting the two-character pilot exposes a separate historical-record section for the two-revision setting.
- Main generation and scoring commands use only E1–E4.
- The Agent runner rejects a two-revision run on the 30-target main list. Historical pilot reproduction remains supported.
- All existing model outputs and human evaluation files are preserved without content changes.

The original design and correction history is preserved in [the archived Agent notes](RUN_AGENT.md) and [the team handoff](TEAM_HANDOFF.md).
