# Qwen3-8B direct-generation baseline

This is the first baseline. Qwen receives only a target character and the scope of *The Analects*. It receives no corpus passages, reference senses, development examples, or test examples. It has no retrieval or revision loop.

## Setup

1. Install and start [Ollama](https://ollama.com/download).
2. On each computer that will run this local model, download it once:

```bash
ollama pull qwen3:8b
```

The Q4_K_M model download is about 5.2 GB; inference needs additional memory. If this computer has already run `道` with `qwen3:8b`, the model is already installed here and you can proceed directly to `信`. A teammate's separate computer needs its own Ollama installation and model download. The Python script uses only the standard library and needs no API key.

## Run

Open a terminal in your own copy of this project. Replace the placeholder path below with the location of your copy; no username or fixed computer path is required.

```bash
cd /path/to/analects-lexicon-agent
python3 scripts/run_direct.py --word 信
```

To run both words listed in `data/splits/target_words.json`:

```bash
python3 scripts/run_direct.py
```

The script locates project files relative to itself, so its data paths do not depend on the terminal's current directory. Do not edit `data/splits/target_words.json` just to rerun an individual word; use `--word`.

## Saved outputs

Every run creates a new `outputs/qwen_direct/<run_id>/` directory:

- `lexicon.jsonl`: one entry per completed word, with Chinese and English definitions and local sense IDs.
- `config.json`: requested words, model digest, quantization, Ollama version, and generation settings.
- `01_request.json`, `01_response.json`, and subsequent numbered files: exact requests and raw responses, including duration and token counts when returned by Ollama.

Direct generation has no retrieved evidence, so `evidence_passage_ids` is empty. Every entry remains `unreviewed` until a human evaluates it. The English definitions are model outputs, **not** James Legge's published translations. If a batch stops early, completed entries and received raw responses remain saved; check for the final `Completed` message before treating a batch as finished.

The run uses `temperature=0`, `seed=42`, and `think=false`. Keep these settings and the model version consistent across comparable Qwen methods. These settings help reproducibility but do not guarantee identical text across hardware or Ollama versions. The baseline does not receive this project's test text, although pretraining exposure to *The Analects* cannot be ruled out.

## English translation of the actual Chinese prompt

The model is deliberately prompted in Chinese. The code in `scripts/run_direct.py` is the authoritative prompt; the translation below is for reviewers and must not be sent to the model as a replacement unless the experiment is rerun.

**System message:** “You are an assistant compiling a Classical Chinese lexicon. Answer in the specified JSON format, distinguish senses, and do not invent evidence.”

**User message:** “Create a Classical Chinese–English bilingual entry for the target character ‘{word}’ in *The Analects*. Rely on your existing knowledge and list only distinct senses you believe occur in *The Analects*. Explain each sense briefly in modern Chinese and give a corresponding English definition; do not split synonymous paraphrases into separate senses. No corpus or retrieval tools are provided in this run. Do not invent example sentences, quotations, chapter numbers, or references. Omit senses you are unsure about; if none can be proposed, return an empty `senses` array. Return only JSON conforming to the supplied schema.”

## Troubleshooting and references

If the script cannot connect, start Ollama. If using the command-line server, run `ollama serve` in another terminal only when the service is not already running. If the model is missing, run `ollama pull qwen3:8b` on that computer.

API documentation: [chat](https://docs.ollama.com/api/chat), [structured outputs](https://docs.ollama.com/capabilities/structured-outputs), and [model details](https://ollama.com/library/qwen3:8b).
