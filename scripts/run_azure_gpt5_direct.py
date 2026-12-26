#!/usr/bin/env python3
"""Run the GPT-5 direct-generation baseline through an Azure OpenAI deployment.

Uses the exact system and user messages from run_qwen_direct.py, with no corpus passages.
Requires AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_DEPLOYMENT, and AZURE_OPENAI_API_KEY.
The API key is sent only in the HTTP header and is never written to output files.
"""

import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from run_qwen_direct import SCHEMA, make_request, validate


ROOT = Path(__file__).resolve().parent.parent
MAX_COMPLETION_TOKENS = 4096
REASONING_EFFORT = "low"


def azure_url(endpoint):
    base = endpoint.rstrip("/")
    parsed = urlparse(base)
    hostname = parsed.hostname or ""
    allowed = (
        hostname.endswith(".openai.azure.com")
        or hostname.endswith(".services.ai.azure.com")
        or hostname.endswith(".cognitiveservices.azure.com")
    )
    if parsed.scheme != "https" or not allowed or parsed.query or parsed.fragment:
        raise ValueError("AZURE_OPENAI_ENDPOINT must be an HTTPS Azure OpenAI or Foundry endpoint.")
    if not base.endswith("/openai/v1"):
        base += "/openai/v1"
    return base + "/chat/completions"


def save_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def make_azure_request(word, deployment):
    qwen_request = make_request(word)
    return {
        "model": deployment,
        "messages": qwen_request["messages"],
        "response_format": {
            "type": "json_schema",
            "json_schema": {"name": "analects_lexicon_entry", "strict": True, "schema": SCHEMA},
        },
        "reasoning_effort": REASONING_EFFORT,
        "max_completion_tokens": MAX_COMPLETION_TOKENS,
    }


def call_azure(url, api_key, payload):
    request = Request(
        url,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json", "api-key": api_key},
        method="POST",
    )
    with urlopen(request, timeout=180) as response:
        return json.load(response)


def parse_response(response, word):
    choices = response.get("choices") or []
    if not choices:
        raise ValueError(f"No completion choice for {word}; inspect the saved raw response.")
    choice = choices[0]
    if choice.get("finish_reason") != "stop":
        raise ValueError(f"Generation for {word} ended with {choice.get('finish_reason')}; inspect the raw response.")
    content = (choice.get("message") or {}).get("content")
    if not isinstance(content, str):
        raise ValueError(f"No text content for {word}; inspect the saved raw response.")
    entry = json.loads(content)
    validate(entry, word)
    return entry


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--word", help="Run one character instead of the full target list")
    parser.add_argument("--targets", type=Path, default=ROOT / "data/splits/target_words_main_30.json",
                        help="Target list JSON; defaults to the main 30-character experiment")
    args = parser.parse_args()
    endpoint = os.environ.get("AZURE_OPENAI_ENDPOINT", "").strip()
    deployment = os.environ.get("AZURE_OPENAI_DEPLOYMENT", "").strip()
    api_key = os.environ.get("AZURE_OPENAI_API_KEY", "").strip()
    missing = [name for name, value in (
        ("AZURE_OPENAI_ENDPOINT", endpoint),
        ("AZURE_OPENAI_DEPLOYMENT", deployment),
        ("AZURE_OPENAI_API_KEY", api_key),
    ) if not value]
    if missing:
        parser.error("Set these environment variables first: " + ", ".join(missing))
    url = azure_url(endpoint)
    words = [args.word] if args.word else json.loads(
        args.targets.read_text(encoding="utf-8")
    )["words"]

    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S_%fZ")
    output = ROOT / "outputs/gpt5_direct" / run_id
    output.mkdir(parents=True)
    save_json(output / "config.json", {
        "method": "direct", "provider": "azure_openai", "run_id": run_id,
        "words": words, "deployment": deployment, "targets_file": str(args.targets),
        "endpoint": url, "reasoning_effort": REASONING_EFFORT,
        "max_completion_tokens": MAX_COMPLETION_TOKENS,
        "scope": "Analects", "supplied_passages": [], "review_status": "unreviewed",
        "note": "Same messages and entry schema as Qwen; GPT-5 temperature and seed are omitted.",
    })
    print(f"Run output: {output}", flush=True)

    with (output / "lexicon.jsonl").open("w", encoding="utf-8") as lexicon:
        for index, word in enumerate(words, start=1):
            print(f"[{index}/{len(words)}] Generating: {word}...", flush=True)
            payload = make_azure_request(word, deployment)
            save_json(output / f"{index:02d}_request.json", payload)
            response = call_azure(url, api_key, payload)
            save_json(output / f"{index:02d}_response.json", response)
            entry = parse_response(response, word)
            senses = [dict(sense, sense_id=f"S{i}") for i, sense in enumerate(entry["senses"], start=1)]
            record = {
                "word": word, "senses": senses, "scope": "Analects", "method": "direct",
                "provider": "azure_openai", "deployment": deployment,
                "model": response.get("model", deployment), "run_id": run_id,
                "review_status": "unreviewed", "evidence_passage_ids": [],
            }
            lexicon.write(json.dumps(record, ensure_ascii=False) + "\n")
            lexicon.flush()
            print(f"  Saved {len(senses)} senses; usage: {response.get('usage', {})}")
    print("Completed. Generated entries have not been manually reviewed.")


if __name__ == "__main__":
    try:
        main()
    except HTTPError as error:
        key = os.environ.get("AZURE_OPENAI_API_KEY", "")
        details = error.read().decode("utf-8", errors="replace")[:2000]
        if key:
            details = details.replace(key, "[redacted]")
        raise SystemExit(f"Azure request failed (HTTP {error.code}): {details}")
    except (URLError, TimeoutError) as error:
        raise SystemExit(f"Azure connection failed: {error}")
    except (ValueError, json.JSONDecodeError) as error:
        raise SystemExit(str(error))
