#!/usr/bin/env python3
"""Run a bounded Qwen lexicon agent using discovery passages only.

The agent sees four fixed bilingual chapters, proposes senses, and chooses
which additional discovery chapters to inspect from concordance previews.
It can stop or revise once/twice. At most eight full chapter pairs are shown.
All choices, tool results, prompts, and raw model replies are saved.
"""

import argparse
import json
import math
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError

from run_direct import MODEL, OPTIONS, ROOT, SYSTEM, api, save_json
from run_fixed_retrieval import load_discovery


INITIAL_K = 4
MAX_FULL_PASSAGES = 8
PROMPT_VERSION = "agent_v1"
SENSE_SCHEMA = {
    "type": "object",
    "properties": {
        "definition_zh": {"type": "string"},
        "definition_en": {"type": "string"},
        "evidence_passage_ids": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["definition_zh", "definition_en", "evidence_passage_ids"],
    "additionalProperties": False,
}
DECISION_SCHEMA = {
    "type": "object",
    "properties": {
        "word": {"type": "string"},
        "senses": {"type": "array", "items": SENSE_SCHEMA},
        "next_passage_ids": {"type": "array", "items": {"type": "string"}},
        "decision_reason_zh": {"type": "string"},
    },
    "required": ["word", "senses", "next_passage_ids", "decision_reason_zh"],
    "additionalProperties": False,
}


def search_corpus(rows, word, seen_ids):
    """Return discovery-only concordance previews, sorted by passage ID."""
    results = []
    for row in sorted(rows, key=lambda item: item["passage_id"]):
        if word not in row["zh"] or row["passage_id"] in seen_ids:
            continue
        position = row["zh"].find(word)
        preview = row["zh"][max(0, position - 22):position + 23]
        results.append({"passage_id": row["passage_id"], "preview_zh": preview})
    return results


def get_passages(by_id, ids):
    """Fetch only IDs from the already loaded discovery corpus."""
    return [by_id[passage_id] for passage_id in ids]


def make_request(word, seen, previews, previous, budget):
    passages = "\n\n".join(
        f"[{row['passage_id']}] 古文：{row['zh']}\n英译：{row['en']}" for row in seen
    )
    choices = "\n".join(f"[{item['passage_id']}] {item['preview_zh']}" for item in previews)
    previous_text = "无；这是第一次提出词义。" if previous is None else json.dumps(
        {"senses": previous["senses"]}, ensure_ascii=False
    )
    if budget:
        next_instruction = (
            f"你可以从候选预览中选择 0 到 {budget} 个新的 passage_id 进一步核查。"
            "优先选看起来可能增加、区分或推翻现有义项的不同语境。"
            "如果当前证据已经足够，也可以选择空数组并停止。"
        )
    else:
        next_instruction = "本轮必须完成词条；next_passage_ids 返回空数组。"
    prompt = (
        f"请为《论语》中的目标字“{word}”建立可追溯的古汉语—英语词条。"
        "只能使用下列已查看的《论语》古文及 James Legge 英译作为义项证据。"
        "英译仅辅助理解语境，不要把整句译文当成字义。"
        "每个义项给出简短现代汉语和英文定义，并在 evidence_passage_ids 中列出至少一个"
        "已查看、确实支持该义项的章节 ID；不要引用候选预览或未查看章节作为义项证据。"
        "区分不同含义，合并同义改写；删去没有证据的猜测。"
        "不要使用其他语料、词典、开发集或测试集。\n"
        f"上一版词条：{previous_text}\n"
        f"{next_instruction}\n"
        "decision_reason_zh 用一句话概述本轮为何补查或停止，不需要详细推理。\n"
        "只返回符合以下结构的 JSON：\n" + json.dumps(DECISION_SCHEMA, ensure_ascii=False)
        + "\n\n已查看的完整章节：\n" + passages
        + ("\n\n可选的发现集候选预览（仅供决定下一次查看什么）：\n" + choices if budget else "")
    )
    return {
        "model": MODEL,
        "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}],
        "stream": False, "think": False, "format": DECISION_SCHEMA, "options": OPTIONS,
    }


def validate_decision(entry, word, seen_ids, candidate_ids, budget):
    if not isinstance(entry, dict) or entry.get("word") != word:
        raise ValueError(f"Invalid agent decision for {word}: target word mismatch.")
    senses = entry.get("senses")
    next_ids = entry.get("next_passage_ids")
    if not isinstance(senses, list) or not isinstance(next_ids, list):
        raise ValueError(f"Invalid agent decision for {word}: missing senses or next IDs.")
    if not isinstance(entry.get("decision_reason_zh"), str):
        raise ValueError(f"Invalid agent decision for {word}: missing decision reason.")
    if any(
        not isinstance(pid, str) or pid not in (candidate_ids | seen_ids) for pid in next_ids
    ):
        raise ValueError(f"Invalid agent search choice for {word}; inspect the saved response.")
    allowed_evidence_ids = seen_ids | candidate_ids if budget else seen_ids
    for sense in senses:
        if not isinstance(sense, dict) or any(
            not isinstance(sense.get(field), str) or not sense[field].strip()
            for field in ("definition_zh", "definition_en")
        ):
            raise ValueError(f"Invalid agent sense definition for {word}.")
        evidence = sense.get("evidence_passage_ids")
        if not isinstance(evidence, list) or (not evidence and not budget) or len(evidence) != len(set(evidence)) or any(
            not isinstance(pid, str) or pid not in allowed_evidence_ids for pid in evidence
        ):
            raise ValueError(f"Invalid evidence IDs for {word}; inspect the saved response.")


def run_word(word, rows, by_id, max_revisions, output, index):
    initial = [row for row in sorted(rows, key=lambda item: item["passage_id"]) if word in row["zh"]][:INITIAL_K]
    if len(initial) < INITIAL_K:
        raise ValueError(f"Fewer than {INITIAL_K} discovery chapters contain {word}.")
    seen = list(initial)
    seen_ids = {row["passage_id"] for row in seen}
    trace = {
        "word": word, "initial_passage_ids": [row["passage_id"] for row in initial],
        "tool_calls": [], "model_calls": [], "stop_reason": None,
    }
    trace["tool_calls"].append({
        "tool": "get_passages", "purpose": "fixed initial context",
        "passage_ids": [row["passage_id"] for row in initial],
    })
    previous = None
    for step in range(max_revisions + 1):
        remaining_rounds = max_revisions - step
        budget = math.ceil((MAX_FULL_PASSAGES - len(seen)) / remaining_rounds) if remaining_rounds else 0
        previews = search_corpus(rows, word, seen_ids) if budget else []
        if budget:
            trace["tool_calls"].append({
                "tool": "search_corpus", "query": word, "excluded_ids": sorted(seen_ids),
                "candidate_count": len(previews), "result_ids": [p["passage_id"] for p in previews],
            })
        request = make_request(word, seen, previews, previous, budget)
        stem = f"{index:02d}_step{step}"
        save_json(output / f"{stem}_request.json", request)
        print(f"  Model call {step + 1}: {len(seen)} full passages, {len(previews)} previews", flush=True)
        response = api("/api/chat", request)
        save_json(output / f"{stem}_response.json", response)
        if not response.get("done") or response.get("done_reason") == "length":
            raise ValueError(f"Agent generation for {word}, step {step}, ended early.")
        decision = json.loads(response["message"]["content"])
        validate_decision(decision, word, seen_ids, {p["passage_id"] for p in previews}, budget)
        save_json(output / f"{stem}_decision.json", decision)
        requested_ids = decision["next_passage_ids"]
        # Tool policy, not the model prompt, enforces both the passage budget
        # and novelty. Repeated or already viewed IDs expose no new evidence.
        novel_ids = []
        ignored_ids = []
        for pid in requested_ids:
            if pid in seen_ids or pid in novel_ids:
                ignored_ids.append(pid)
            else:
                novel_ids.append(pid)
        next_ids = novel_ids[:budget]
        if len(novel_ids) > budget:
            print(f"  Search request capped from {len(novel_ids)} novel IDs to {budget}", flush=True)
        if ignored_ids:
            print(f"  Ignored {len(ignored_ids)} already viewed or duplicate IDs", flush=True)
        provisional_ids = sorted({
            pid for sense in decision["senses"] for pid in sense["evidence_passage_ids"]
            if pid not in seen_ids
        })
        trace["model_calls"].append({
            "step": step, "request_file": f"{stem}_request.json", "response_file": f"{stem}_response.json",
            "seen_passage_ids": [row["passage_id"] for row in seen],
            "requested_next_ids": requested_ids, "selected_next_ids": next_ids,
            "ignored_next_ids": ignored_ids,
            "search_budget": budget,
            "provisional_unviewed_evidence_ids": provisional_ids,
            "decision_reason_zh": decision["decision_reason_zh"],
            "prompt_tokens": response.get("prompt_eval_count"),
            "generated_tokens": response.get("eval_count"),
            "duration_ns": response.get("total_duration"),
        })
        if not next_ids:
            # A stopped or final entry must cite full chapters, never previews.
            validate_decision(decision, word, seen_ids, set(), 0)
            previous = decision
            trace["stop_reason"] = (
                "revision_limit_reached" if not budget else
                "no_novel_passage_requested" if requested_ids else "no_more_search_requested"
            )
            break
        new_rows = get_passages(by_id, next_ids)
        trace["tool_calls"].append({"tool": "get_passages", "purpose": "agent-selected context", "passage_ids": next_ids})
        seen.extend(new_rows)
        seen_ids.update(next_ids)
        # A draft can mention a candidate preview, but it is not evidence.
        # Carry forward only references that the tool has fetched in full.
        previous = dict(decision, senses=[
            dict(sense, evidence_passage_ids=[
                pid for pid in sense["evidence_passage_ids"] if pid in seen_ids
            ])
            for sense in decision["senses"]
        ])
    assert previous is not None
    senses = [dict(sense, sense_id=f"S{i}") for i, sense in enumerate(previous["senses"], 1)]
    record = {
        "word": word, "senses": senses, "scope": "Analects", "method": "agent",
        "model": MODEL, "run_id": output.name, "review_status": "unreviewed",
        "evidence_passage_ids": [row["passage_id"] for row in seen],
    }
    trace["final_seen_passage_ids"] = record["evidence_passage_ids"]
    trace["final_sense_count"] = len(senses)
    trace["tool_calls"].append({"tool": "update_lexicon", "word": word, "sense_count": len(senses)})
    save_json(output / f"{index:02d}_trace.json", trace)
    return record, trace


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--word", help="Run one target word; default: all pilot words")
    parser.add_argument("--max-revisions", type=int, choices=(1, 2), default=1)
    args = parser.parse_args()
    allowed = json.loads((ROOT / "data/splits/target_words.json").read_text(encoding="utf-8"))["words"]
    if args.word and args.word not in allowed:
        parser.error(f"--word must be one of: {', '.join(allowed)}")
    words = [args.word] if args.word else allowed
    rows, discovery_sha256 = load_discovery()
    by_id = {row["passage_id"]: row for row in rows}
    models = api("/api/tags")["models"]
    model_info = next((item for item in models if item["name"] == MODEL), None)
    if model_info is None:
        raise ValueError(f"{MODEL} is not installed. Run: ollama pull {MODEL}")
    version = api("/api/version")

    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S_%fZ")
    output = ROOT / "outputs/qwen_agent" / run_id
    output.mkdir(parents=True)
    save_json(output / "config.json", {
        "method": "agent", "prompt_version": PROMPT_VERSION, "run_id": run_id,
        "words": words, "model_info": model_info, "ollama_version": version,
        "options": OPTIONS, "think": False, "initial_k": INITIAL_K,
        "max_full_passages": MAX_FULL_PASSAGES, "max_revisions": args.max_revisions,
        "retrieval_source": "data/splits/discovery.jsonl",
        "retrieval_source_sha256": discovery_sha256,
        "scope": "Analects", "review_status": "unreviewed",
        "note": "Only discovery is read. Candidate snippets are extra visible context beyond the eight full pairs.",
    })
    print(f"Run output: {output}", flush=True)
    with (output / "lexicon.jsonl").open("w", encoding="utf-8") as lexicon:
        for index, word in enumerate(words, 1):
            print(f"[{index}/{len(words)}] Agent for {word}", flush=True)
            record, trace = run_word(word, rows, by_id, args.max_revisions, output, index)
            lexicon.write(json.dumps(record, ensure_ascii=False) + "\n")
            lexicon.flush()
            print(f"  Saved {len(record['senses'])} senses, {len(record['evidence_passage_ids'])} full passages, {len(trace['model_calls'])} model calls", flush=True)
    print("Completed. Evidence support and generated senses need human review.")


if __name__ == "__main__":
    try:
        main()
    except HTTPError as error:
        raise SystemExit(f"Ollama request failed (HTTP {error.code}): {error.read().decode('utf-8', errors='replace')}")
    except (URLError, TimeoutError) as error:
        raise SystemExit(f"Ollama call failed: {error}. Start Ollama and verify the installed model.")
    except ValueError as error:
        raise SystemExit(str(error))
