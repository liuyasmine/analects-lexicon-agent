# GPT-5 direct-generation baseline on Azure

This baseline gives Azure GPT-5 the **same Chinese system and user messages and the same entry schema** as the local Qwen direct baseline. Neither model receives discovery, dev, test, BNU labels, or retrieval tools in this condition. The Azure model is called through the [Azure OpenAI v1 Chat Completions endpoint](https://learn.microsoft.com/en-us/rest/api/microsoft-foundry/azureopenai/chat); the deployment name is passed as `model`.

## 1. Create a deployment

In [Microsoft Foundry](https://ai.azure.com/), create or select a Foundry/Azure OpenAI resource under the Azure subscription with your credit. In the model catalog, choose **`gpt-5`** (not `gpt-5-mini`, `gpt-5-nano`, or a later GPT-5.x variant), and deploy it using a **Standard pay-per-token** option available in your region, such as Global Standard. Do not select provisioned reserved capacity for this two-word pilot. Record the deployment name, the endpoint, the underlying model version, the deployment type, and the Azure region. Model availability depends on the region and subscription. See Microsoft's [deployment quickstart](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) and [region availability table](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure-region-availability).

You need the endpoint, deployment name, and an API key from **your own** resource. Never send the key in chat or commit it to the project. Credits alone are not an endpoint or a model deployment.

## 2. Set the three variables on your Mac

From the project directory in a zsh terminal, replace the two visible placeholders with your resource details. The key prompt below hides what you type and does not put the key itself into the shell command history.

```zsh
export AZURE_OPENAI_ENDPOINT='https://YOUR-RESOURCE.openai.azure.com/'
export AZURE_OPENAI_DEPLOYMENT='YOUR-GPT5-DEPLOYMENT-NAME'
printf 'Paste Azure API key (input hidden): '
read -s AZURE_OPENAI_API_KEY
printf '\n'
export AZURE_OPENAI_API_KEY
```

The endpoint may also be a Foundry project endpoint. The script accepts an Azure endpoint with or without the trailing `/openai/v1/` path. These environment variables apply only to the current terminal session. The script does **not** save the API key.

## 3. Run exactly two target words

Test one word first; if it works, run the other. This avoids repeating a paid call if the Azure deployment or output format needs correction.

```bash
python3 scripts/run_azure_gpt5_direct.py --word 道
python3 scripts/run_azure_gpt5_direct.py --word 信
```

Each call creates a new directory under `outputs/gpt5_direct/<run_id>/` with `config.json`, the exact request **without the API key**, the raw response with token usage, and `lexicon.jsonl`. The lexicon format matches the Qwen direct baseline and can be passed to `scripts/prepare_dev_scoring.py` as two `--lexicon` arguments. Generated senses remain `unreviewed` until the team scores them on dev. Do not use the test labels for tuning.

The Azure request uses JSON Schema structured output, `reasoning_effort=low`, and a 4,096-token completion cap. GPT-5's temperature and seed are omitted because its API parameters differ from Ollama's; the shared task, prompts, and output schema are held constant and the exact settings are recorded. The [Microsoft structured-output guide](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/structured-outputs) documents the `response_format` request used here.

If the API returns 401/403, check the key and permission; if it says deployment not found, check the deployment name and endpoint; if it says model or SKU unavailable, return to the region/deployment settings. Save the error in the experiment log. Do not claim a GPT-5 baseline until `lexicon.jsonl` contains both words and the raw responses show completed calls.
