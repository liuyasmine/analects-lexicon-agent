#!/usr/bin/env python3
"""Build a separate, human-curated E3 lexicon from completed post-test review.

This never changes the original model output or its held-out test scores.
The curated lexicon has no independent held-out score on the same examples.
"""

import argparse
import copy
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path


BASE_RUN = "20261225T161329_218391Z"
BASE = Path("outputs/qwen_fixed_retrieval") / BASE_RUN / "lexicon.jsonl"
REVIEW = Path("evaluation/main_30_chars/post_test/candidate_review.csv")
MANIFEST = Path("evaluation/main_30_chars/post_test/manifest.json")
SCORES = Path("evaluation/main_30_chars/test/scoring_qwen_fixed_retrieval.csv")
REFERENCE = Path("evaluation/main_30_chars/test/reference_annotations.csv")
TARGETS = Path("data/splits/target_words_main_30.json")
ACTIONS = {"add_sense", "revise_sense", "add_usage_note", "no_change", "uncertain"}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def read_jsonl(path):
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def one_definition(rows):
    definitions = {(row["curated_definition_zh"].strip(), row["curated_definition_en"].strip()) for row in rows}
    if len(definitions) != 1 or any(not part for pair in definitions for part in pair):
        raise ValueError(f"Conflicting or incomplete definitions: {[row['example_id'] for row in rows]}")
    return next(iter(definitions))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--out", type=Path, default=Path("outputs/post_test_curated_e3/curation_v1"))
    args = parser.parse_args()
    root = args.root.resolve()
    out = args.out if args.out.is_absolute() else root / args.out
    if out.exists():
        raise FileExistsError(f"Curated output already exists: {out}")

    manifest = json.loads((root / MANIFEST).read_text(encoding="utf-8"))
    paths = {
        "base_lexicon.jsonl": root / BASE,
        "scoring_qwen_fixed_retrieval.csv": root / SCORES,
        "reference_annotations.csv": root / REFERENCE,
    }
    for name, path in paths.items():
        if sha256(path) != manifest["input_sha256"][name]:
            raise ValueError(f"Frozen input changed after review preparation: {name}")

    targets = json.loads((root / TARGETS).read_text(encoding="utf-8"))["words"]
    original = read_jsonl(root / BASE)
    if [entry["word"] for entry in original] != targets:
        raise ValueError("The E3 base does not match the fixed 30-character order")
    entries = {entry["word"]: copy.deepcopy(entry) for entry in original}
    scores = {row["example_id"]: row for row in read_csv(root / SCORES)}
    review = read_csv(root / REVIEW)
    expected_ids = {key for key, row in scores.items() if row["coverage_score_0_1_2"] in {"0", "1"}}
    if len(review) != len(expected_ids) or {row["example_id"] for row in review} != expected_ids:
        raise ValueError("Review rows must match all and only E3 test scores of 0 or 1")

    additions = defaultdict(list)
    revisions = defaultdict(list)
    usage_notes = defaultdict(list)
    for row in review:
        example_id = row["example_id"]
        base = scores[example_id]
        if any(row[key] != base[key] for key in ("word", "passage_id")) or row["base_score_0_1_2"] != base["coverage_score_0_1_2"]:
            raise ValueError(f"Review source does not match the frozen score: {example_id}")
        if row["review_decision"] not in ACTIONS or row["review_decision"] == "uncertain":
            raise ValueError(f"Resolve review decision before building: {example_id}")
        word = row["word"]
        action = row["review_decision"]
        if action == "add_sense":
            group = row["merge_group"].strip()
            if not group or row["related_existing_sense_id"].strip():
                raise ValueError(f"An added sense needs a merge group and no existing sense ID: {example_id}")
            additions[(word, group)].append(row)
        elif action == "revise_sense":
            sense_id = row["related_existing_sense_id"].strip()
            if sense_id not in {sense["sense_id"] for sense in entries[word]["senses"]}:
                raise ValueError(f"Unknown existing sense ID for {example_id}: {sense_id}")
            revisions[(word, sense_id)].append(row)
        elif action == "add_usage_note":
            if not row["curator_notes"].strip():
                raise ValueError(f"A usage note needs explanation: {example_id}")
            usage_notes[word].append(row)

    changes = []
    for (word, sense_id), rows in revisions.items():
        definition_zh, definition_en = one_definition(rows)
        sense = next(s for s in entries[word]["senses"] if s["sense_id"] == sense_id)
        old = {key: sense[key] for key in ("definition_zh", "definition_en")}
        sense.update({"definition_zh": definition_zh, "definition_en": definition_en,
                      "curation_action": "revised_after_test",
                      "post_test_example_ids": [row["example_id"] for row in rows],
                      "original_model_definition": old})
        changes.append({"word": word, "action": "revise_sense", "sense_id": sense_id,
                        "example_ids": sense["post_test_example_ids"], "old": old,
                        "new": {"definition_zh": definition_zh, "definition_en": definition_en}})

    for (word, group), rows in additions.items():
        definition_zh, definition_en = one_definition(rows)
        senses = entries[word]["senses"]
        next_number = max((int(s["sense_id"][1:]) for s in senses if s["sense_id"].startswith("S") and s["sense_id"][1:].isdigit()), default=0) + 1
        sense_id = f"S{next_number}"
        sense = {"sense_id": sense_id, "definition_zh": definition_zh,
                 "definition_en": definition_en, "curation_action": "added_after_test",
                 "post_test_example_ids": [row["example_id"] for row in rows],
                 "review_group": group}
        senses.append(sense)
        changes.append({"word": word, "action": "add_sense", "sense_id": sense_id,
                        "example_ids": sense["post_test_example_ids"],
                        "new": {"definition_zh": definition_zh, "definition_en": definition_en}})

    for word, rows in usage_notes.items():
        entries[word]["post_test_usage_notes"] = [
            {"example_id": row["example_id"], "note_en": row["curator_notes"].strip(),
             "reference_meaning_zh": row["reference_meaning_zh"]} for row in rows
        ]
        changes.extend({"word": word, "action": "add_usage_note", "example_ids": [row["example_id"]],
                        "note_en": row["curator_notes"].strip()} for row in rows)

    changed_words = {change["word"] for change in changes}
    for entry in entries.values():
        entry["base_retrieved_passage_ids"] = entry.pop("evidence_passage_ids", [])
        entry["base_method"] = "qwen_fixed_retrieval"
        entry["base_run_id"] = BASE_RUN
        entry["method"] = "post_test_curated_e3"
        entry["run_id"] = out.name
        entry["review_status"] = "partially_curated_post_test" if entry["word"] in changed_words else "unreviewed_original_e3"
    out.mkdir(parents=True)
    with (out / "lexicon.jsonl").open("x", encoding="utf-8") as stream:
        for word in targets:
            stream.write(json.dumps(entries[word], ensure_ascii=False) + "\n")
    (out / "changes.json").write_text(json.dumps(changes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out / "config.json").write_text(json.dumps({
        "method": "post_test_curated_e3", "stage": "main_30_chars", "words": targets,
        "targets_file": str(TARGETS),
        "base_run_id": BASE_RUN, "base_lexicon": str(BASE),
        "review_file": str(REVIEW), "review_sha256": sha256(root / REVIEW),
        "reviewer": "team_joint_consensus", "score_status": "not_independently_tested",
        "model_calls": 0, "change_count": len(changes), "changed_words": sorted(changed_words),
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Created {len(targets)} curated entries with {len(changes)} distinct changes in {out}")
    print("This human-assisted version has no independent held-out score on the original 78 examples.")


if __name__ == "__main__":
    main()
