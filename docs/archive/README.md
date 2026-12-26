# Historical documentation

These files preserve earlier instructions, pilot decisions and development observations. They are historical snapshots, not the current main_30_chars run guide. Current commands and paths are in the [main README](../../README.md); current procedures are in [METHODS](../METHODS.md).

## Two-character pilot and development history

- [Original project README](README_pilot_original.md)
- [Team handoff and earlier pilot results](TEAM_HANDOFF.md)
- [Frozen two-character test protocol](TEST_EVALUATION.md)
- [Original direct-generation guide](RUN_QWEN.md)
- [Original fixed-retrieval guide](RUN_FIXED_RETRIEVAL.md)
- [Agent design, incomplete attempts and protocol corrections](RUN_AGENT.md)
- [Original evaluation preparation](EVALUATION_PREP.md)

Pilot CSVs now live in `evaluation/pilot_2_chars/dev/` and `evaluation/pilot_2_chars/test/`. Their contents and the timestamped output artifacts are preserved. Historical documents below retain their original wording and commands; consult the current README for runnable paths. Some old runs are partial but contain per-character entries used in the preserved pilot assessment. Their directories are not discarded simply because another target failed.

## Earlier configuration notes

- [Rule30 selection note before documentation consolidation](SELECTION_RULE30.md)
- [Historical Azure setup note](RUN_AZURE_GPT5.md)
- [Historical Vercel setup note](RUN_VERCEL_GPT5.md)

Provider notes are unrefreshed configuration history. They can mention the removed exploratory target list or older settings and should not be used as current run commands. GPT setup has been deferred and no API test is performed as part of this cleanup.

The superseded qualitative 30-character configuration, its researcher materials and its associated run were moved out of the active project into an external backup at the user's request. They are not part of the current experiment.

The original target-selection source is preserved as [select_rule30_original.py.txt](select_rule30_original.py.txt). Its hash matches the original `script_sha256` in the selection manifest. The renamed current script implements the same selection rule with English messages.

## Consolidated supporting notes

The main README is the current everyday guide. These supporting documents were archived to keep the active documentation small:

- [Interface and API details](UI.md)
- [Filename migration and historical compatibility](NAMING.md)
- [Two-revision pilot record](PILOT_HISTORY.md)

They preserve useful detail without adding steps to the normal workflow. The project now has a single `requirements.txt` for runtime dependencies.
