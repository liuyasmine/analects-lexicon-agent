#!/usr/bin/env python3
"""Run the GPT-5 direct-generation baseline through Vercel AI Gateway.

Set AI_GATEWAY_API_KEY, then explicitly select --targets or --word.
Only target characters are supplied; no corpus or reference answers are read.
"""

import argparse
import hashlib
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from run_qwen_direct import ROOT, SCHEMA, make_request, save_json, validate


BASE_URL = "https://ai-gateway.vercel.sh/v1"
MODEL = "openai/gpt-5"
REASONING_EFFORT = "low"
MAX_COMPLETION_TOKENS = 4096
PROVIDER_OPTIONS = {"gateway": {"only": ["azure"]}}


def call_gateway(path, key, payload=None):
    """Send the API key only in the request header; never save it to artifacts."""
    data = None if payload is None else json.dumps(payload, ensure_ascii=False).encode("utf-8")
    request = Request(BASE_URL + path, data=data, headers={
        "Authorization": f"Bearer {key}", "Content-Type": "application/json",
    })
    with urlopen(request, timeout=180) as response:
        return json.load(response)


def make_gateway_request(word):
    """Reuse the Qwen prompts and entry schema, with one independent request per target."""
    return {
        "model": MODEL, "messages": make_request(word)["messages"], "stream": False,
        "response_format": {
            "type": "json_schema",
            "json_schema": {"name": "analects_lexicon_entry", "strict": True, "schema": SCHEMA},
        },
        "reasoning_effort": REASONING_EFFORT,
        "max_completion_tokens": MAX_COMPLETION_TOKENS,
        "providerOptions": PROVIDER_OPTIONS,  # Restrict the upstream provider; do not substitute another model.
    }


def parse_response(response, word):
    """Validate model identity, completion status and structure, not semantic correctness."""
    model = response.get("model", "").removeprefix("openai/")
    if model not in {"gpt-5", "gpt-5-2025-08-07"}:
        raise ValueError(f"Unexpected GPT-5 model identity: {response.get('model')}; inspect the raw response.")
    choices = response.get("choices") or []
    if not choices or choices[0].get("finish_reason") != "stop":
        raise ValueError(f"Generation for {word} did not finish normally; truncated output is not saved as an entry.")
    content = (choices[0].get("message") or {}).get("content")
    if not isinstance(content, str) or not content.strip():
        raise ValueError(f"No final answer for {word}; inspect the raw response for a refusal or error.")
    entry = json.loads(content)
    validate(entry, word)
    return entry


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--word", help="Run only the explicitly selected character")
    selection.add_argument("--targets", type=Path,
                           help="Explicit target JSON file containing a words array")
    parser.add_argument("--check", action="store_true", help="Check the model catalogue without generating entries; catalogue access does not prove inference access")
    args = parser.parse_args()
    if not args.check and not args.word and not args.targets:
        parser.error("Choose --check, --word or --targets explicitly; no batch runs by default.")
    key = os.environ.get("AI_GATEWAY_API_KEY", "").strip()
    if not key:
        parser.error("Set AI_GATEWAY_API_KEY in your environment; see docs/PROVIDERS.md for configuration.")

    # Catalogue lookup does not generate entries or establish available inference quota.
    models = call_gateway("/models", key)["data"]
    model_info = next((item for item in models if item["id"] == MODEL), None)
    if model_info is None:
        raise ValueError(f"{MODEL} is not in the model catalogue; no other model was substituted.")
    if args.check:
        print(f"Catalogue access succeeded and lists {MODEL}. Inference access still requires a generation request.")
        return

    target_sha256 = None
    if args.word:
        words = [args.word]
    else:
        raw = args.targets.read_bytes()
        words = json.loads(raw)["words"]
        target_sha256 = hashlib.sha256(raw).hexdigest()
    if not isinstance(words, list) or not words or any(not isinstance(w, str) or not w.strip() for w in words):
        raise ValueError("The target words array must contain nonempty strings.")
    if len(set(words)) != len(words):
        raise ValueError("Duplicate targets would cause repeated requests; remove duplicates first.")

    # Create a separate run directory using the established entry format.
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S_%fZ")
    output = ROOT / "outputs/gpt5_direct" / run_id
    output.mkdir(parents=True)
    save_json(output / "config.json", {
        "method": "direct", "provider": "vercel_ai_gateway", "run_id": run_id,
        "words": words, "requested_model": MODEL, "model_info": model_info,
        "endpoint": BASE_URL + "/chat/completions", "reasoning_effort": REASONING_EFFORT,
        "max_completion_tokens": MAX_COMPLETION_TOKENS, "providerOptions": PROVIDER_OPTIONS,
        "targets_sha256": target_sha256, "targets_file": str(args.targets) if args.targets else None,
        "scope": "Analects", "supplied_passages": [],
        "review_status": "unreviewed",
        "note": "Same messages and entry schema as Qwen; model/version metadata is provider-reported.",
    })
    print(f"Run output: {output}", flush=True)

    with (output / "lexicon.jsonl").open("w", encoding="utf-8") as lexicon:
        for index, word in enumerate(words, 1):
            print(f"[{index}/{len(words)}] Generating: {word}...", flush=True)
            payload = make_gateway_request(word)
            save_json(output / f"{index:02d}_request.json", payload)
            started = time.perf_counter()
            response = call_gateway("/chat/completions", key, payload)
            elapsed = round(time.perf_counter() - started, 3)
            # Save the raw response before parsing so failed requests remain inspectable.
            save_json(output / f"{index:02d}_response.json", response)
            entry = parse_response(response, word)
            senses = [dict(sense, sense_id=f"S{i}") for i, sense in enumerate(entry["senses"], 1)]
            record = {
                "word": word, "senses": senses, "scope": "Analects", "method": "direct",
                "provider": "vercel_ai_gateway", "requested_model": MODEL,
                "model": response["model"], "run_id": run_id, "review_status": "unreviewed",
                "evidence_passage_ids": [], "usage": response.get("usage", {}), "elapsed_seconds": elapsed,
            }
            lexicon.write(json.dumps(record, ensure_ascii=False) + "\n")
            lexicon.flush()
            print(f"  Saved {len(senses)} proposed senses; usage: {record['usage']}")
    print("Completed. Entries are not human-verified. Check Vercel AI Gateway logs for usage and cost.")


if __name__ == "__main__":
    try:
        main()
    except HTTPError as error:
        key = os.environ.get("AI_GATEWAY_API_KEY", "")
        details = error.read().decode("utf-8", errors="replace")
        if key:
            details = details.replace(key, "[redacted]")
        raise SystemExit(f"Vercel request failed (HTTP {error.code}): {details[:2000]}")
    except (URLError, TimeoutError) as error:
        raise SystemExit(f"Vercel connection failed: {error}. Check the connection before retrying.")
    except ValueError as error:
        raise SystemExit(str(error))
