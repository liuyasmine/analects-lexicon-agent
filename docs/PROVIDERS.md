# GPT-5 Baseline Configuration

The repository includes two provider runners for the same direct-generation task. They reuse the Qwen baseline's original prompts and entry schema, supplying the target character without corpus examples. Provider availability, account eligibility and pricing must be checked with the selected service. This naming update does not establish API access or produce GPT-5 results.

## Vercel AI Gateway

Set `AI_GATEWAY_API_KEY` in the terminal environment. The runner is configured for `openai/gpt-5` and restricts upstream routing to Azure. An explicit selection is required; invoking it without arguments does not generate a batch.

```bash
# Catalogue check only; this does not prove inference access.
python3 scripts/run_vercel_gpt5_direct.py --check

# Main experiment; makes paid model requests if the account has access.
python3 scripts/run_vercel_gpt5_direct.py \
  --targets data/splits/target_words_main_30.json
```

## Azure OpenAI

Set `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_DEPLOYMENT` and `AZURE_OPENAI_API_KEY` in the terminal environment. The deployment must be the intended GPT-5 model; record and inspect the actual response model metadata.

```bash
python3 scripts/run_azure_gpt5_direct.py \
  --targets data/splits/target_words_main_30.json
```

Both runners also accept `--word` for a single character. Each generation run creates a new directory under `outputs/gpt5_direct/`, preserving the requests, raw responses and generated entries. API keys are sent in request headers and are not saved to these artifacts. Generated entries require the same human evaluation as the Qwen conditions.

The read-only interface shows the four planned main conditions: E1 GPT-5 direct, E2 Qwen direct, E3 Qwen fixed retrieval and E4 Qwen Agent with at most one revision. Vercel and Azure are two routes to the same E1 condition, not separate comparison methods. A configured GPT runner is not evidence that a GPT baseline has been executed or evaluated. Earlier provider notes remain in `docs/archive/` as historical records.
