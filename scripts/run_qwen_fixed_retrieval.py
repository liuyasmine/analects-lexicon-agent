#!/usr/bin/env python3
"""Run the one-shot Qwen keyword-retrieval baseline on discovery passages only.

For each target word, select the first eight discovery chapters containing the
exact Chinese character, sorted by passage_id. The ranking and K are fixed
before dev scoring. There is one retrieval and one model call per word; no
revision, reference dictionary, dev examples, or test examples are supplied.
"""

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError

from run_qwen_direct import MODEL, OPTIONS, ROOT, SCHEMA, SYSTEM, api, save_json, validate


TOP_K = 8
RETRIEVAL_RULE = "Exact character match in discovery zh; passage_id ascending; first 8 chapters"
DISCOVERY = ROOT / "data/splits/discovery.jsonl"


def load_discovery():
    raw = DISCOVERY.read_bytes()
    rows = [json.loads(line) for line in raw.decode("utf-8").splitlines() if line.strip()]
    ids = set()
    for row in rows:
        passage_id = row.get("passage_id")
        if row.get("split") != "discovery" or not passage_id or passage_id in ids:
            raise ValueError("Discovery data has a missing, duplicate, or non-discovery passage.")
        if not isinstance(row.get("zh"), str) or not isinstance(row.get("en"), str):
            raise ValueError(f"Missing parallel text for {passage_id}.")
        ids.add(passage_id)
    return rows, hashlib.sha256(raw).hexdigest()


def retrieve(rows, word):
    """Use text matching and a stable ID tie-break, without sense labels."""
    matches = sorted((row for row in rows if word in row["zh"]), key=lambda row: row["passage_id"])
    selected = matches[:TOP_K]
    if not selected:
        raise ValueError(f"No discovery passage contains {word}.")
    return matches, selected


def make_request(word, passages):
    context = "\n\n".join(
        f"[{row['passage_id']}] 古文：{row['zh']}\n英译：{row['en']}" for row in passages
    )
    # English translation for reference (paper appendix)
    # Create a Classical Chinese–English dictionary entry for the target word “[target]”
    # in the Analects.
    #
    # The passages below were obtained through a single fixed retrieval step. They
    # contain the original Classical Chinese text of the Analects and James Legge's
    # English translation. Use only these chapters to list the distinct senses of the
    # target word that they support. These chapters may not cover every use in the
    # Analects.
    #
    # For each sense, give a brief explanation in modern Chinese and a corresponding
    # brief English definition. Do not list synonymous paraphrases as separate senses.
    #
    # Use the English translation to help you understand the context. Do not treat the
    # translation of an entire sentence as the meaning of the target word. Do not use
    # any other corpora, dictionaries, or retrieval tools. Do not write example
    # sentences, quotations, chapter numbers, or references.
    #
    # Omit any senses you are unsure of. If you cannot propose any senses, return an
    # empty array in senses.
    #
    # Return only JSON conforming to the following schema: [schema].
    #
    # Retrieved chapters: [bilingual passages].
    prompt = (
        f"请为《论语》中的目标词“{word}”生成一个古汉语—英语双语词条。\n"
        "下面是一次固定检索得到的《论语》古文和 James Legge 英译。只根据这些章节，"
        "列出目标词在其中能得到支持的不同词义；这些章节未必涵盖《论语》的全部用法。\n"
        "每个词义用简短现代汉语解释，并给出对应的简短英文定义；不要把同义改写拆成多个义项。\n"
        "英译是理解上下文的辅助材料，不要把整句英译当作目标词的词义。"
        "不要使用其他语料、词典或检索工具。不要编写例句、引文、章号或参考来源。\n"
        "不确定的词义不要列入；无法提出词义时，senses 返回空数组。\n"
        "只返回符合以下结构的 JSON：\n" + json.dumps(SCHEMA, ensure_ascii=False)
        + "\n\n检索到的章节：\n" + context
    )
    return {
        "model": MODEL,
        "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}],
        "stream": False,
        "think": False,
        "format": SCHEMA,
        "options": OPTIONS,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--word", help="Run one character instead of the full target list")
    parser.add_argument("--targets", type=Path, default=ROOT / "data/splits/target_words_main_30.json",
                        help="Target list JSON; current experiment: data/splits/target_words_main_30.json")
    parser.add_argument("--num-ctx", type=int, default=OPTIONS["num_ctx"],
                        help="Ollama context window; keep the same value across Qwen methods")
    args = parser.parse_args()
    OPTIONS["num_ctx"] = args.num_ctx
    allowed_words = json.loads(args.targets.read_text(encoding="utf-8"))["words"]
    if args.word and args.word not in allowed_words:
        parser.error(f"--word must be one of: {', '.join(allowed_words)}")
    words = [args.word] if args.word else allowed_words
    rows, discovery_sha256 = load_discovery()

    models = api("/api/tags")["models"]
    model_info = next((item for item in models if item["name"] == MODEL), None)
    if model_info is None:
        raise ValueError(f"{MODEL} is not installed. Run: ollama pull {MODEL}")
    version = api("/api/version")

    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S_%fZ")
    output = ROOT / "outputs/qwen_fixed_retrieval" / run_id
    output.mkdir(parents=True)
    save_json(output / "config.json", {
        "method": "fixed_retrieval", "run_id": run_id, "words": words, "targets_file": str(args.targets),
        "model_info": model_info, "ollama_version": version, "options": OPTIONS, "think": False,
        "retrieval_source": "data/splits/discovery.jsonl",
        "retrieval_source_sha256": discovery_sha256,
        "retrieval_rule": RETRIEVAL_RULE, "top_k": TOP_K,
        "scope": "Analects", "review_status": "unreviewed",
        "notes": "Retrieved pairs and generated senses need human review; no gold labels enter the request.",
    })
    print(f"Run output: {output}", flush=True)

    with (output / "lexicon.jsonl").open("w", encoding="utf-8") as lexicon:
        for index, word in enumerate(words, 1):
            matches, selected = retrieve(rows, word)
            print(f"[{index}/{len(words)}] {word}: {len(matches)} matches, first {len(selected)} retrieved", flush=True)
            save_json(output / f"{index:02d}_retrieval.json", {
                "word": word, "candidate_count": len(matches), "rule": RETRIEVAL_RULE,
                "selected_passages": [
                    {"passage_id": row["passage_id"], "zh": row["zh"], "en": row["en"]}
                    for row in selected
                ],
            })
            request = make_request(word, selected)
            save_json(output / f"{index:02d}_request.json", request)
            response = api("/api/chat", request)
            save_json(output / f"{index:02d}_response.json", response)
            if not response.get("done") or response.get("done_reason") == "length":
                raise ValueError(f"Generation for {word} ended early; inspect the saved raw response.")
            entry = json.loads(response["message"]["content"])
            validate(entry, word)
            senses = [dict(sense, sense_id=f"S{i}") for i, sense in enumerate(entry["senses"], 1)]
            record = {
                "word": word, "senses": senses, "scope": "Analects", "method": "fixed_retrieval",
                "model": response["model"], "run_id": run_id, "review_status": "unreviewed",
                "evidence_passage_ids": [row["passage_id"] for row in selected],
            }
            lexicon.write(json.dumps(record, ensure_ascii=False) + "\n")
            lexicon.flush()
            for sense in senses:
                print(f"  {sense['sense_id']}: {sense['definition_zh']} / {sense['definition_en']}")
    print("Completed. Retrieved pairs and generated senses have not been manually reviewed.")


if __name__ == "__main__":
    try:
        main()
    except HTTPError as error:
        raise SystemExit(f"Ollama request failed (HTTP {error.code}): {error.read().decode('utf-8', errors='replace')}")
    except (URLError, TimeoutError) as error:
        raise SystemExit(f"Ollama call failed: {error}. Start Ollama and verify the installed model.")
    except ValueError as error:
        raise SystemExit(str(error))
