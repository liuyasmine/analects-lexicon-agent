"""Read saved artifacts. This module never calls a model or writes evaluation data."""

import csv
import json
import re
from pathlib import Path

from opencc import OpenCC

from scripts.experiment_paths import (
    MAIN, PILOT, TARGET_FILES, METHODS, CURATED_METHODS, PILOT_ONLY_METHODS, methods_for, run_experiment,
)


def read_json(path, default=None):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default


def read_entries(path):
    entries = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                entry = json.loads(line)
            except json.JSONDecodeError:
                continue  # A batch may still be writing its final line.
            if isinstance(entry, dict) and isinstance(entry.get("word"), str):
                entries[entry["word"]] = entry
    return entries


class ProjectStore:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.converter = OpenCC("t2s")
        self.targets = {}
        for experiment, filename in TARGET_FILES.items():
            data = read_json(self.root / "data/splits" / filename, {})
            self.targets[experiment] = data.get("words", [])
        self.discovery = {}
        source = self.root / "data/splits/discovery.jsonl"
        for line in source.read_text(encoding="utf-8").splitlines():
            if line.strip():
                row = json.loads(line)
                if row.get("split") != "discovery":
                    raise ValueError("The API source must contain discovery chapters only.")
                self.discovery[row["passage_id"]] = row

    def resolve_word(self, word, experiment):
        if experiment not in self.targets:
            raise ValueError("Unknown experiment.")
        word = word.strip()
        if not re.fullmatch(r"[\u3400-\u9fff]", word):
            raise ValueError("Enter one Chinese character.")
        key = self.converter.convert(word)
        for target in self.targets[experiment]:
            if self.converter.convert(target) == key:
                return target
        raise ValueError("This character is not included in the selected experiment.")

    def runs(self):
        result = []
        for path in sorted((self.root / "outputs").glob("*/*/config.json"), reverse=True):
            config = read_json(path, {})
            planned = config.get("words", [])
            experiment = run_experiment(config)
            if experiment not in self.targets:
                continue
            method = path.parent.parent.name
            if config.get("method") == "agent" and config.get("max_revisions") in (1, 2):
                method = f"qwen_agent_{config['max_revisions']}rev"
            if method not in {item["id"] for item in methods_for(experiment)}:
                continue
            entries = read_entries(path.parent / "lexicon.jsonl")
            info = config.get("model_info") or {}
            result.append({
                "id": str(path.parent.relative_to(self.root / "outputs")),
                "run_id": path.parent.name, "experiment": experiment, "method": method,
                "planned_words": planned, "saved_words": list(entries),
                "planned_count": len(planned), "saved_count": len(entries),
                "complete": bool(planned) and set(entries) == set(planned),
                "model": (next((entry.get("model") for entry in entries.values() if entry.get("model")), None)
                          or info.get("name") or info.get("id") or info.get("model")
                          or config.get("requested_model") or config.get("deployment") or "Not recorded"),
                "max_revisions": config.get("max_revisions"),
                "num_ctx": config.get("options", {}).get("num_ctx"),
                "_entries": entries, "_folder": path.parent,
            })
        return result

    @staticmethod
    def public_run(run):
        return {key: value for key, value in run.items() if not key.startswith("_")}

    def catalog(self):
        return {
            "experiments": [{"id": key, "words": words,
                             "method_ids": [item["id"] for item in methods_for(key)]}
                            for key, words in self.targets.items()],
            "methods": METHODS,
            "curated_methods": CURATED_METHODS,
            "pilot_methods": PILOT_ONLY_METHODS,
            "runs": [self.public_run(run) for run in self.runs()],
            "discovery_chapters": len(self.discovery),
            "read_only": True, "model_calls_enabled": False,
        }

    def select_run(self, experiment, method, word, run_id=None):
        if method not in {item["id"] for item in methods_for(experiment)}:
            raise ValueError("This method is not available in the selected experiment.")
        runs = [run for run in self.runs() if run["experiment"] == experiment and run["method"] == method]
        if run_id:
            for run in runs:
                if run["id"] == run_id:
                    return run
            raise ValueError("The selected run is not available for this method.")
        return next((run for run in runs if word in run["_entries"]), runs[0] if runs else None)

    def find_trace(self, run, word):
        for path in sorted(run["_folder"].glob("*_trace.json")):
            trace = read_json(path, {})
            if trace.get("word") == word:
                return trace
        return None

    def evaluation_rows(self, experiment, filename):
        path = self.root / "evaluation" / experiment / "test" / filename
        if not path.is_file():
            return []
        with path.open(encoding="utf-8-sig", newline="") as stream:
            return list(csv.DictReader(stream))

    def evaluation(self):
        return {
            "overall": self.evaluation_rows(MAIN, "comparison.csv"),
            "rows": self.evaluation_rows(MAIN, "comparison_by_word.csv"),
        }

    def sense_examples(self, entry, experiment, method):
        """Keep reader examples separate from the model's original evidence."""
        word = entry["word"]
        curated = method == "post_test_curated_e3"
        source_method = "qwen_fixed_retrieval" if curated else method
        run_id = entry.get("base_run_id") if curated else entry.get("run_id")
        scores = self.evaluation_rows(experiment, f"scoring_{source_method}.csv")
        matches = [row for row in scores if row["word"] == word and row["run_id"] == run_id
                   and row["coverage_score_0_1_2"] in {"1", "2"}]
        references = {}
        if curated:
            references = {row["example_id"]: row for row in
                          self.evaluation_rows(experiment, "reference_annotations.csv")}
        contexts = entry.get("base_retrieved_passage_ids", entry.get("evidence_passage_ids", []))
        if not contexts:
            contexts = [row["passage_id"] for row in self.search(word)["items"]]

        examples = {}
        for sense in entry.get("senses", []):
            sid = sense["sense_id"]
            cited = sense.get("evidence_passage_ids", [])
            revision_ids = sense.get("post_test_example_ids", [])
            if cited:
                rows = [self.discovery[pid] for pid in cited if pid in self.discovery]
                if rows:
                    examples[sid] = {"kind": "citation", "passages": rows}
                    continue
            if revision_ids:
                selected = [references[key] for key in revision_ids if key in references]
                kind = "curation"
            else:
                selected = [row for row in matches if row["matching_sense_id"] == sid]
                exact = [row for row in selected if row["coverage_score_0_1_2"] == "2"]
                kind = "reviewed" if exact else "partial"
                selected = exact or selected
            if selected:
                examples[sid] = {"kind": kind, "passages": [
                    {"passage_id": row["passage_id"], "zh": row["marked_zh"],
                     "en": row["translation_en"]} for row in selected
                ]}
                continue
            # For an unmapped sense, prefer a short passage containing a word from
            # the English gloss. This is a browsing aid, not a sense annotation.
            candidates = [self.discovery[pid] for pid in contexts if pid in self.discovery]
            if candidates:
                gloss = set(re.findall(r"[a-z]{4,}", sense.get("definition_en", "").lower()))
                gloss -= {"that", "with", "from", "someone", "something", "indicates", "meaning"}
                def relevance(row):
                    words = set(re.findall(r"[a-z]{4,}", row["en"].lower()))
                    return len(words & gloss), -len(row["zh"])
                example = max(candidates, key=relevance)
                examples[sid] = {"kind": "context", "passages": [example]}
        return examples

    def entry(self, word, experiment, method, run_id=None):
        word = self.resolve_word(word, experiment)
        if method not in {item["id"] for item in METHODS + CURATED_METHODS + PILOT_ONLY_METHODS}:
            raise ValueError("Unknown method.")
        run = self.select_run(experiment, method, word, run_id)
        entry = run["_entries"].get(word) if run else None
        response = {
            "word": word, "experiment": experiment, "method": method,
            "status": "ready" if entry is not None else "not_saved" if run else "not_run",
            "entry": entry, "run": self.public_run(run) if run else None,
            "passages": [], "unresolved_evidence_ids": [], "trace_available": False,
        }
        if entry is not None:
            response["sense_examples"] = self.sense_examples(entry, experiment, method)
            ids = list(entry.get("evidence_passage_ids") or [])
            for sense in entry.get("senses", []):
                ids.extend(sense.get("evidence_passage_ids") or [])
            ids = list(dict.fromkeys(ids))
            response["passages"] = [self.discovery[pid] for pid in ids if pid in self.discovery]
            response["unresolved_evidence_ids"] = [pid for pid in ids if pid not in self.discovery]
            response["trace_available"] = self.find_trace(run, word) is not None
        return response

    def trace(self, word, experiment, method, run_id=None):
        word = self.resolve_word(word, experiment)
        run = self.select_run(experiment, method, word, run_id)
        trace = self.find_trace(run, word) if run else None
        if trace is None:
            return {"available": False, "word": word, "run": self.public_run(run) if run else None}
        calls = []
        for call in trace.get("model_calls", []):
            public = {key: call.get(key) for key in (
                "step", "seen_passage_ids", "requested_next_ids", "selected_next_ids",
                "ignored_next_ids", "decision_reason_zh", "prompt_tokens", "generated_tokens", "duration_ns")}
            request_name = Path(str(call.get("request_file", ""))).name
            decision_name = request_name.replace("_request.json", "_decision.json")
            decision = read_json(run["_folder"] / decision_name, {}) if request_name else {}
            public["senses"] = decision.get("senses", [])
            calls.append(public)
        return {"available": True, "word": word, "run": self.public_run(run),
                "initial_passage_ids": trace.get("initial_passage_ids", []),
                "final_seen_passage_ids": trace.get("final_seen_passage_ids", []),
                "stop_reason": trace.get("stop_reason"), "model_calls": calls,
                "tool_calls": trace.get("tool_calls", [])}

    def search(self, word, limit=8):
        word = word.strip()
        if not re.fullmatch(r"[\u3400-\u9fff]", word):
            raise ValueError("Enter one Chinese character.")
        key = self.converter.convert(word)
        for target in self.targets[MAIN] + self.targets[PILOT]:
            if self.converter.convert(target) == key:
                word = target
                break
        matches = [row for _, row in sorted(self.discovery.items()) if word in row["zh"]]
        items = []
        for row in matches[:limit]:
            position = row["zh"].find(word)
            items.append({"passage_id": row["passage_id"],
                          "preview_zh": row["zh"][max(0, position-22):position+23]})
        return {"word": word, "total": len(matches), "items": items, "source_split": "discovery"}

    def passages(self, ids):
        ids = list(dict.fromkeys(ids))
        if len(ids) > 8:
            raise ValueError("Request at most eight chapters at a time.")
        if any(pid not in self.discovery for pid in ids):
            raise ValueError("Only construction-set chapter IDs are accepted.")
        return [self.discovery[pid] for pid in ids]
