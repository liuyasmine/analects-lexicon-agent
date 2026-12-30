#!/usr/bin/env python3
"""Run bounded evidence selection and one revision for each target."""

import argparse
import json
import math
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from filelock import FileLock

from run_qwen_direct import MODEL, OPTIONS, ROOT, SYSTEM, api, save_json
from run_qwen_fixed_retrieval import load_discovery


INITIAL_K = 4
MAX_FULL_PASSAGES = 8
API_SEARCH_LIMIT = 349  # every construction chapter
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


class LocalTools:
    """Run the two corpus tools in this process (used for the main experiment)."""

    name = "python"

    def __init__(self, rows):
        self.rows = sorted(rows, key=lambda row: row["passage_id"])
        self.by_id = {row["passage_id"]: row for row in rows}

    def search_corpus(self, word):
        """Return a preview of every construction chapter containing the character."""
        results = []
        for row in self.rows:
            if word in row["zh"]:
                position = row["zh"].find(word)
                preview = row["zh"][max(0, position - 22):position + 23]
                results.append({"passage_id": row["passage_id"], "preview_zh": preview})
        return results

    def get_passages(self, ids):
        """Return complete bilingual construction chapters."""
        return [self.by_id[passage_id] for passage_id in ids]


class ApiTools:
    """Call the same two tools through the project's HTTP API."""

    name = "http"

    def __init__(self, base_url, corpus_sha256):
        self.base_url = base_url.rstrip("/")
        if self.call("/api/health").get("construction_corpus_sha256") != corpus_sha256:
            raise ValueError("The tool API uses different or outdated data. Restart scripts/run_ui.py from this project.")

    def call(self, path, payload=None):
        data = None if payload is None else json.dumps(payload).encode("utf-8")
        request = Request(self.base_url + path, data=data, headers={"Content-Type": "application/json"})
        try:
            with urlopen(request, timeout=30) as response:
                return json.loads(response.read().decode("utf-8"))
        except HTTPError as error:
            raise ValueError(f"Tool API error {error.code}: {error.read().decode('utf-8', errors='replace')}") from error
        except (URLError, TimeoutError) as error:
            raise ValueError(f"Cannot reach the tool API at {self.base_url}. Start scripts/run_ui.py first. ({error})") from error

    def search_corpus(self, word):
        result = self.call("/api/tools/search_corpus?" + urlencode({"word": word, "limit": API_SEARCH_LIMIT}))
        if result["total"] != len(result["items"]):
            raise ValueError("The tool API did not return every matching chapter.")
        return result["items"]

    def get_passages(self, ids):
        return self.call("/api/tools/get_passages", {"ids": ids})["passages"]


def make_request(word, seen, previews, previous, budget):
    """Present full chapters as evidence and previews only as search choices."""
    passages = "\n\n".join(
        f"[{row['passage_id']}] 古文：{row['zh']}\n英译：{row['en']}" for row in seen
    )
    choices = "\n".join(f"[{item['passage_id']}] {item['preview_zh']}" for item in previews)
    previous_text = "无；这是第一次提出词义。" if previous is None else json.dumps(
        {"senses": previous["senses"]}, ensure_ascii=False
    )
    if budget:
        # English translation for reference (paper appendix)
        # The previous entry field reads “ None. This is the first attempt to propose
        # senses.” The program inserts the following instruction and supplies the
        # previews.
        #
        # You may select between zero and four new passage IDs from the candidate
        # previews for further examination. Prioritize contrasting contexts that might
        # reveal a new sense, distinguish existing senses, or challenge a proposed
        # interpretation. If the current evidence is sufficient, you may return an empty
        # array and stop.
        next_instruction = (
            f"你可以从候选预览中选择 0 到 {budget} 个新的 passage_id 进一步核查。"
            "优先选看起来可能增加、区分或推翻现有义项的不同语境。"
            "如果当前证据已经足够，也可以选择空数组并停止。"
        )
    else:
        # English translation for reference (paper appendix)
        # When the agent requests more passages, the program supplies the previous draft
        # and all chapters read in full. It omits the previews and inserts the following
        # instruction.
        #
        # You must complete the entry in this round. Return an empty array in
        # next_passage_ids.
        next_instruction = "本轮必须完成词条；next_passage_ids 返回空数组。"
    # The Chinese prompt requires bilingual senses, full-chapter citations and no external data.
    # English translation for reference (paper appendix)
    # Create a Classical Chinese–English dictionary entry for the target character
    # “[target]” in the Analects so that each sense can be traced to its source. Use
    # only the passages from the Analects that you have already read below and James
    # Legge's English translations as evidence for the senses. Use the English
    # translation only to help you understand the context. Do not treat the translation
    # of an entire sentence as the meaning of the character.
    #
    # For each sense, give brief definitions in modern Chinese and English. In
    # evidence_passage_ids, list at least one ID of a chapter you have read that
    # genuinely supports the sense. Do not cite candidate previews or unread chapters as
    # evidence.
    #
    # Distinguish different meanings, merge synonymous paraphrases, and remove
    # unsupported guesses. Do not use other corpora, dictionaries, the development set,
    # or the test set.
    #
    # Previous entry: [previous draft].
    #
    # [Instruction for the current round.]
    #
    # In decision_reason_zh, briefly explain in one sentence why you chose to search
    # further or stop in this round. No detailed reasoning is required.
    #
    # Return only JSON conforming to the following schema: [schema].
    #
    # Full chapters already read: [bilingual passages].
    #
    # Optional previews of candidates from the construction set (only for deciding what
    # to read next): [Chinese previews].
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


class CitationError(ValueError):
    """A sense cites a preview or an unread chapter."""

def validate_decision(entry, word, seen_ids, candidate_ids, budget):
    """Validate structure and citation provenance, not sense accuracy."""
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
            raise CitationError(f"Invalid evidence IDs for {word}; inspect the saved response.")


def run_word(word, tools, max_revisions, output, index):
    """Run one target, preserving every model decision and tool action."""
    matches = tools.search_corpus(word)
    if len(matches) < INITIAL_K:
        raise ValueError(f"Fewer than {INITIAL_K} discovery chapters contain {word}.")
    initial = tools.get_passages([item["passage_id"] for item in matches[:INITIAL_K]])
    seen = list(initial)
    seen_ids = {row["passage_id"] for row in seen}
    trace = {
        "word": word, "initial_passage_ids": [row["passage_id"] for row in initial],
        "tool_access": tools.name, "tool_calls": [], "model_calls": [], "stop_reason": None,
    }
    trace["tool_calls"].append({
        "tool": "get_passages", "purpose": "fixed initial context",
        "passage_ids": [row["passage_id"] for row in initial],
    })
    previous = None
    for step in range(max_revisions + 1):
        remaining_rounds = max_revisions - step
        budget = math.ceil((MAX_FULL_PASSAGES - len(seen)) / remaining_rounds) if remaining_rounds else 0
        previews = [item for item in matches if item["passage_id"] not in seen_ids] if budget else []
        if budget:
            trace["tool_calls"].append({
                "tool": "search_corpus", "query": word, "excluded_ids": sorted(seen_ids),
                "candidate_count": len(previews), "result_ids": [p["passage_id"] for p in previews],
            })
        candidates = {p["passage_id"] for p in previews}
        base = f"{index:02d}_step{step}"
        stem = base
        attempt = 0
        while (output / f"{stem}_request.json").exists():
            attempt += 1
            stem = f"{base}_attempt{attempt}"
        request = make_request(word, seen, previews, previous, budget)
        # Reuse the interrupted draft when its original context still matches.
        old = output / f"{base}_decision.json"
        if step == 0 and old.exists() and not (output / f"{base}_repair_request.json").exists() and not (output / f"{index:02d}_trace.json").exists():
            original = json.loads((output / f"{base}_request.json").read_text())
            if original == request:
                stem = base
        for retry in range(2):
            if stem == base and attempt:
                decision = json.loads(old.read_text())
                response = json.loads((output / f"{stem}_response.json").read_text())
            else:
                save_json(output / f"{stem}_request.json", request)
                response = api("/api/chat", request)
                save_json(output / f"{stem}_response.json", response)
                if not response.get("done") or response.get("done_reason") == "length":
                    raise ValueError(f"Agent generation for {word}, step {step}, ended early.")
                decision = json.loads(response["message"]["content"])
                save_json(output / f"{stem}_decision.json", decision)
            try:
                validate_decision(decision, word, seen_ids, candidates, budget)
                if not budget or not candidates.intersection(decision["next_passage_ids"]):
                    validate_decision(decision, word, seen_ids, set(), 0)
                break
            except CitationError as error:
                if retry:
                    raise
                trace.setdefault("citation_retries", []).append({
                    "step": step, "rejected_response": f"{stem}_response.json",
                    "prompt_tokens": response.get("prompt_eval_count"),
                    "generated_tokens": response.get("eval_count"),
                    "duration_ns": response.get("total_duration"), "error": str(error),
                })
                stem += "_repair"
                while (output / f"{stem}_request.json").exists():
                    stem += "_retry"
                request = make_request(word, seen, previews, previous, budget)
                # Ask for a corrected complete entry; retain the rejected draft in the trace.
                # English translation for reference (paper appendix)
                # If a citation fails validation, the program appends the following
                # instruction to the prompt for that round.
                #
                # The citations in your previous response were invalid. Check the draft
                # below again and return the complete corrected entry. For each sense,
                # cite only the IDs of chapters you have read in full. Do not repeat IDs
                # or use previews as evidence. Delete any sense that lacks sufficient
                # support. If you need to examine further chapters, put the new chapter
                # IDs only in next_passage_ids.
                #
                # Chapter IDs already read: [IDs].
                #
                # Original draft: [response with invalid citations].
                request["messages"][1]["content"] += (
                    "\n上次回答的引用无效。请重新核对以下草稿，完整返回修正后的词条。"
                    "每个义项只引用已读全文的章号，不重复，也不要把预览当成证据。"
                    "没有充分依据的义项请删除。若需要补查，请将新章号只放在 next_passage_ids 中。"
                    "已读章号：" + "、".join(sorted(seen_ids)) +
                    "\n原草稿：" + json.dumps(decision, ensure_ascii=False)
                )
                save_json(output / f"{stem}_retry_log.json", trace)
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
        new_rows = tools.get_passages(next_ids)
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
    """Start or resume a run without replacing completed entries."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--word", help="Run one character from the selected target list")
    parser.add_argument("--max-revisions", type=int, choices=(1, 2), default=1,
                        help="Main experiment: 1. Value 2 is restricted to the historical two-character pilot.")
    parser.add_argument("--targets", type=Path, default=ROOT / "data/splits/target_words_main_30.json",
                        help="Target list JSON; current experiment: data/splits/target_words_main_30.json")
    parser.add_argument("--num-ctx", type=int, default=OPTIONS["num_ctx"],
                        help="Ollama context window; keep the same value across Qwen methods")
    parser.add_argument("--tools-api", metavar="URL",
                        help="Use the corpus tools through the running HTTP API, e.g. http://127.0.0.1:8000")
    parser.add_argument("--resume", help="Continue an existing run by its timestamp ID")
    args = parser.parse_args()
    OPTIONS["num_ctx"] = args.num_ctx
    allowed = json.loads(args.targets.read_text(encoding="utf-8"))["words"]
    if args.max_revisions == 2 and set(allowed) != {"道", "信"}:
        parser.error("Two revisions are retained only for the historical 道/信 pilot. The main experiment uses --max-revisions 1.")
    if args.word and args.word not in allowed:
        parser.error(f"--word must be one of: {', '.join(allowed)}")
    words = [args.word] if args.word else allowed
    rows, discovery_sha256 = load_discovery()
    tools = ApiTools(args.tools_api, discovery_sha256) if args.tools_api else LocalTools(rows)
    models = api("/api/tags")["models"]
    model_info = next((item for item in models if item["name"] == MODEL), None)
    if model_info is None:
        raise ValueError(f"{MODEL} is not installed. Run: ollama pull {MODEL}")
    version = api("/api/version")

    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S_%fZ")
    output = ROOT / "outputs/qwen_agent" / run_id
    config = {
        "method": "agent", "prompt_version": PROMPT_VERSION, "run_id": run_id,
        "words": words, "targets_file": str(args.targets), "model_info": model_info, "ollama_version": version,
        "options": OPTIONS, "think": False, "initial_k": INITIAL_K,
        "max_full_passages": MAX_FULL_PASSAGES, "max_revisions": args.max_revisions,
        "retrieval_source": "data/splits/discovery.jsonl",
        "retrieval_source_sha256": discovery_sha256, "tool_access": tools.name,
        "scope": "Analects", "review_status": "unreviewed",
        "note": "Only discovery is read. Candidate snippets are extra visible context beyond the eight full pairs.",
    }
    if args.resume:
        if not re.fullmatch(r"[0-9]{8}T[0-9]{6}_[0-9]{6}Z", args.resume):
            parser.error("Expected a timestamped run ID.")
        output = ROOT / "outputs/qwen_agent" / args.resume
        saved = json.loads((output / "config.json").read_text())
        for key in ("method", "words", "options", "max_revisions", "prompt_version",
                    "retrieval_source_sha256", "initial_k", "max_full_passages", "think"):
            if saved[key] != config[key]:
                parser.error(f"Resume settings differ: {key}")
        if saved["model_info"]["digest"] != model_info["digest"]:
            parser.error("The installed model differs from the original run.")
    else:
        output.mkdir(parents=True)
        save_json(output / "config.json", config)
    print(f"Run output: {output}", flush=True)
    failures = []
    # Lock the run, including resume checks and writes, on Windows, macOS and Linux.
    with FileLock(str(output / ".run.lock"), timeout=0), (output / "lexicon.jsonl").open(
        "a+" if not args.resume else "r+", encoding="utf-8"
    ) as lexicon:
        lexicon.seek(0)
        completed = [json.loads(line)["word"] for line in lexicon if line.strip()]
        if len(set(completed)) != len(completed) or not set(completed) <= set(words):
            raise ValueError("Invalid saved target list.")
        lexicon.seek(0, 2)
        print(f"Already saved: {len(completed)}/{len(words)}", flush=True)
        for index, word in enumerate(words, 1):
            if word in completed:
                continue
            print(f"[{index}/{len(words)}] Agent for {word}", flush=True)
            try:
                record, trace = run_word(word, tools, args.max_revisions, output, index)
            except (ValueError, KeyError, TypeError) as error:
                failures.append(word)
                with (output / "failures.jsonl").open("a", encoding="utf-8") as log:
                    log.write(json.dumps({"word": word, "index": index, "error": str(error)}, ensure_ascii=False) + "\n")
                print(f"  Skipped {word}: {error}", flush=True)
                continue
            lexicon.write(json.dumps(record, ensure_ascii=False) + "\n")
            lexicon.flush()
            print(f"  Saved {len(record['senses'])} senses, {len(record['evidence_passage_ids'])} full passages, {len(trace['model_calls'])} model calls", flush=True)
    if failures:
        raise SystemExit("Partial run. Retry missing characters with --resume: " + ", ".join(failures))


if __name__ == "__main__":
    try:
        main()
    except HTTPError as error:
        raise SystemExit(f"Ollama request failed (HTTP {error.code}): {error.read().decode('utf-8', errors='replace')}")
    except (URLError, TimeoutError) as error:
        raise SystemExit(f"Ollama call failed: {error}. Start Ollama and verify the installed model.")
    except ValueError as error:
        raise SystemExit(str(error))
