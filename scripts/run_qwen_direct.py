#!/usr/bin/env python3
"""Qwen direct-generation baseline; run python3 scripts/run_qwen_direct.py.

The model sees the target character and Analects scope, but no corpus examples or gold data.
Requires a local Ollama qwen3:8b model. The Python code uses the standard library only.
"""

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parent.parent
MODEL = "qwen3:8b"
URL = "http://localhost:11434"
OPTIONS = {"temperature": 0, "seed": 42, "num_ctx": 4096, "num_predict": 2048}

# Constrain output structure without providing any sense answers.
SCHEMA = {
    "type": "object",
    "properties": {
        "word": {"type": "string"},
        "senses": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "definition_zh": {"type": "string"},
                    "definition_en": {"type": "string"},
                },
                "required": ["definition_zh", "definition_en"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["word", "senses"],
    "additionalProperties": False,
}
# English translation for reference (paper appendix)
# You are an assistant compiling a dictionary of Classical Chinese. Follow the specified
# JSON format, distinguish between senses, and do not invent evidence.
SYSTEM = "你是一名古汉语词典编纂助手。按指定 JSON 格式回答，区分词义，不虚构证据。"


def api(path, payload=None):
    """Call local Ollama without streaming so the full response can be saved."""
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    request = Request(URL + path, data=data, headers={"Content-Type": "application/json"})
    with urlopen(request, timeout=600) as response:
        return json.load(response)


def save_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def make_request(word):
    """Query each word independently, without carrying over earlier answers."""
    # English translation for reference (paper appendix)
    # Create a Classical Chinese–English dictionary entry for the target word “[target]”
    # in the Analects.
    #
    # Rely on your existing knowledge. List only the distinct senses that you believe
    # occur in the Analects.
    #
    # For each sense, give a brief explanation in modern Chinese and a corresponding
    # English definition. Do not list synonymous paraphrases as separate senses.
    #
    # No corpus is provided for this task, and no retrieval tools are used. Do not write
    # example sentences, quotations, chapter numbers, or references.
    #
    # Omit any senses you are unsure of. If you cannot propose any senses, return an
    # empty array in senses.
    #
    # Return only JSON conforming to the following schema: [schema].
    prompt = (
        f"请为《论语》中的目标词“{word}”生成一个古汉语—英语双语词条。\n"
        "依靠你已有的知识，只列出你认为在《论语》中使用的不同词义。\n"
        "每个词义用简短现代汉语解释，并给出对应的英文定义；不要把同义改写拆成多个义项。\n"
        "本次不提供语料，也不使用检索工具。不要编写例句、引文、章号或参考来源。\n"
        "不确定的词义不要列入；无法提出词义时，senses 返回空数组。\n"
        "只返回符合以下结构的 JSON：\n" + json.dumps(SCHEMA, ensure_ascii=False)
    )
    return {
        "model": MODEL,
        "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}],
        "stream": False,
        "think": False,  # Keep thinking mode off across comparable Qwen runs.
        "format": SCHEMA,
        "options": OPTIONS,
    }


def validate(entry, word):
    """Check only structure and target word, not semantic correctness."""
    if not isinstance(entry, dict) or entry.get("word") != word or not isinstance(entry.get("senses"), list):
        raise ValueError(f"Invalid response structure or target word for {word}; inspect the saved raw response.")
    for sense in entry["senses"]:
        if not isinstance(sense, dict) or not all(
            isinstance(sense.get(key), str) and sense[key].strip()
            for key in ("definition_zh", "definition_en")
        ):
            raise ValueError(f"A definition is missing for {word}; inspect the saved raw response.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--word", help="Run one character instead of the full target list")
    parser.add_argument("--targets", type=Path, default=ROOT / "data/splits/target_words_main_30.json",
                        help="Target list JSON; current experiment: data/splits/target_words_main_30.json")
    parser.add_argument("--num-ctx", type=int, default=OPTIONS["num_ctx"],
                        help="Ollama context window; keep the same value across Qwen methods")
    args = parser.parse_args()
    OPTIONS["num_ctx"] = args.num_ctx
    words = [args.word] if args.word else json.loads(
        args.targets.read_text(encoding="utf-8")
    )["words"]

    # Record the installed model digest, quantization, and Ollama version.
    models = api("/api/tags")["models"]
    model_info = next((item for item in models if item["name"] == MODEL), None)
    if model_info is None:
        raise ValueError(f"{MODEL} is not installed. Run: ollama pull {MODEL}")
    version = api("/api/version")

    # Create a new run directory so previous outputs and reviews are preserved.
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S_%fZ")
    output = ROOT / "outputs/qwen_direct" / run_id
    output.mkdir(parents=True)
    save_json(output / "config.json", {
        "method": "direct", "run_id": run_id, "words": words, "targets_file": str(args.targets),
        "model_info": model_info, "ollama_version": version,
        "endpoint": URL, "options": OPTIONS, "think": False,
        "scope": "Analects", "supplied_passages": [], "review_status": "unreviewed",
    })
    print(f"Run output: {output}", flush=True)

    with (output / "lexicon.jsonl").open("w", encoding="utf-8") as lexicon:
        for index, word in enumerate(words, 1):
            print(f"[{index}/{len(words)}] Generating: {word}...", flush=True)
            request = make_request(word)
            save_json(output / f"{index:02d}_request.json", request)
            response = api("/api/chat", request)
            # Save the raw response before parsing, including malformed outputs.
            save_json(output / f"{index:02d}_response.json", response)
            if not response.get("done") or response.get("done_reason") == "length":
                raise ValueError(f"Generation for {word} ended early; inspect the raw response and num_predict.")
            entry = json.loads(response["message"]["content"])
            validate(entry, word)
            # Sense IDs are local to this entry, not IDs from the reference resource.
            senses = [dict(sense, sense_id=f"S{i}") for i, sense in enumerate(entry["senses"], 1)]
            record = {
                "word": word, "senses": senses, "scope": "Analects", "method": "direct",
                "model": response["model"], "run_id": run_id, "review_status": "unreviewed",
                "evidence_passage_ids": [],  # Direct generation has no retrieved evidence.
            }
            lexicon.write(json.dumps(record, ensure_ascii=False) + "\n")
            lexicon.flush()
            for sense in senses:
                print(f"  {sense['sense_id']}：{sense['definition_zh']} / {sense['definition_en']}")
    print("Completed. Generated entries have not been manually reviewed.")


if __name__ == "__main__":
    try:
        main()
    except HTTPError as error:
        raise SystemExit(f"Ollama request failed (HTTP {error.code}): {error.read().decode('utf-8', errors='replace')}")
    except (URLError, TimeoutError) as error:
        raise SystemExit(f"Ollama call failed: {error}. Start Ollama and verify that the model is installed.")
    except ValueError as error:
        raise SystemExit(str(error))
