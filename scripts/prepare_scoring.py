#!/usr/bin/env python3
"""Join reviewed dev or test examples with a generated lexicon for human scoring.

This script does not judge meanings. Pass one or more lexicon.jsonl files;
together they must contain one entry per target word in the chosen split.
"""

import argparse
import csv
import hashlib
import json
import re
from pathlib import Path

from prepare_evaluation import evaluation_directory


OUTPUT_COLUMNS = [
    "example_id", "word", "passage_id", "marked_zh", "translation_en",
    "bnu_sense_id", "reference_meaning_zh", "method", "model", "run_id",
    "generated_senses_en", "matching_sense_id", "coverage_score_0_1_2",
    "error_type", "reviewer_notes",
    "generated_senses_zh", "reference_status",
]


def project_path(root, value):
    path = Path(value)
    return path if path.is_absolute() else root / path


def read_jsonl(path):
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def read_table(path):
    """Read UTF-8 CSV reference or scoring sheets using the established column format."""
    if path.suffix.lower() != ".csv":
        raise ValueError(f"Use a CSV file: {path}")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def read_annotations(path, include_pending=False):
    rows = read_table(path)
    seen = set()
    for row in rows:
        example_id = row["example_id"]
        if example_id in seen:
            raise ValueError(f"Duplicate example_id: {example_id}")
        seen.add(example_id)
    return rows if include_pending else [row for row in rows if row["meaning_zh"].strip()]


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def check_test_inputs(root, annotation_rows, evaluation=None, targets_path=None):
    """Reject changed split inputs or an incomplete/mismatched test reference."""
    evaluation = evaluation or root / "evaluation/main_30_chars/test"
    targets_path = targets_path or root / "data/splits/target_words_main_30.json"
    manifest = json.loads((evaluation / "manifest.json").read_text(encoding="utf-8"))
    expected_hashes = manifest["input_sha256"]
    for name, path in {
        targets_path.name: targets_path,
        "test.jsonl": root / "data/splits/test.jsonl",
        "discovery.jsonl": root / "data/splits/discovery.jsonl",
    }.items():
        if sha256(path) != expected_hashes[name]:
            raise ValueError(f"{name} differs from the frozen test manifest")
    with (evaluation / "test_occurrences.csv").open(encoding="utf-8-sig", newline="") as stream:
        occurrences = list(csv.DictReader(stream))
    expected = set(manifest.get("selected_example_ids", [row["example_id"] for row in occurrences]))
    actual = {row["example_id"] for row in annotation_rows}
    if len(annotation_rows) != len(actual) or actual != expected:
        raise ValueError("Test annotations are incomplete or do not match test occurrences")
    by_id = {row["example_id"]: row for row in occurrences}
    for row in annotation_rows:
        reference = by_id[row["example_id"]]
        if any(row[field] != reference[field] for field in ("word", "passage_id", "marked_zh", "translation_en")):
            raise ValueError(f"Test annotation source differs from occurrence: {row['example_id']}")
    for row in annotation_rows:
        if row["word"] not in manifest["target_words"]:
            raise ValueError(f"Unexpected test target word: {row['word']}")
    split_ids = {}
    for name in ("discovery", "dev", "test"):
        split_ids[name] = {row["passage_id"] for row in read_jsonl(root / "data/splits" / f"{name}.jsonl")}
    if (split_ids["test"] & split_ids["dev"]) or (split_ids["test"] & split_ids["discovery"]):
        raise ValueError("The test split overlaps the dev or discovery split")
    if any(row["passage_id"] not in split_ids["test"] for row in annotation_rows):
        raise ValueError("A test annotation points outside the test split")


def load_lexicon(paths):
    entries = {}
    for path in paths:
        for entry in read_jsonl(path):
            word = entry["word"]
            if word in entries:
                raise ValueError(f"Multiple generated entries for {word}; select one run per word.")
            senses = entry.get("senses", [])
            if not isinstance(senses, list):
                raise ValueError(f"Invalid senses for {word} in {path}")
            for number, sense in enumerate(senses, start=1):
                if not str(sense.get("definition_en", "")).strip():
                    raise ValueError(f"Missing English definition {number} for {word} in {path}")
            entries[word] = entry
    return entries


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent,
                        help="Project directory; defaults to the script's parent project")
    parser.add_argument("--split", choices=("dev", "test"), default="dev",
                        help="Reference split; defaults to dev")
    parser.add_argument("--lexicon", type=Path, action="append", required=True,
                        help="A lexicon.jsonl file; repeat for runs with different words")
    parser.add_argument("--method", required=True,
                        help="Short method label, e.g. qwen_direct")
    parser.add_argument("--out", type=Path,
                        help="Output CSV; defaults to the chosen evaluation directory")
    parser.add_argument("--targets", type=Path, default=Path("data/splits/target_words_main_30.json"))
    parser.add_argument("--eval-dir", type=Path,
                        help="Directory containing this experiment's manifest and occurrence list")
    parser.add_argument("--annotations", type=Path,
                        help="Human reference CSV; defaults to reference_annotations.csv in --eval-dir")
    parser.add_argument("--template", action="store_true",
                        help="Preview layout even before reference meanings are filled; not ready for scoring")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_]+", args.method):
        parser.error("--method must contain only letters, digits, or underscores")
    root = args.root.resolve()
    targets_path = project_path(root, args.targets)
    eval_dir = project_path(root, args.eval_dir) if args.eval_dir else evaluation_directory(root, args.split, targets_path)
    source = project_path(root, args.annotations) if args.annotations else eval_dir / "reference_annotations.csv"
    annotation_rows = read_annotations(source, include_pending=args.template)
    if not annotation_rows:
        raise ValueError(f"No completed {args.split} meanings in {source}")
    if args.split == "test":
        check_test_inputs(root, annotation_rows, eval_dir, targets_path)
    lexicon_paths = [project_path(root, path) for path in args.lexicon]
    entries = load_lexicon(lexicon_paths)
    missing = {row["word"] for row in annotation_rows} - entries.keys()
    if missing:
        raise ValueError(f"No generated lexicon entry for: {', '.join(sorted(missing))}")
    suffix = "_template" if args.template else ""
    output = project_path(root, args.out) if args.out else eval_dir / f"scoring_{args.method}{suffix}.csv"
    output.parent.mkdir(parents=True, exist_ok=True)

    with output.open("x", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=OUTPUT_COLUMNS)
        writer.writeheader()
        for row in annotation_rows:
            entry = entries[row["word"]]
            senses = " | ".join(
                f"{sense.get('sense_id', f'S{number}')}: {sense['definition_en']}"
                for number, sense in enumerate(entry["senses"], start=1)
            )
            writer.writerow({
                "example_id": row["example_id"],
                "word": row["word"],
                "passage_id": row["passage_id"],
                "marked_zh": row["marked_zh"],
                "translation_en": row["translation_en"],
                "bnu_sense_id": row["bnu_sense_id"],
                "reference_meaning_zh": row["meaning_zh"],
                "method": args.method,
                "model": entry.get("model", ""),
                "run_id": entry.get("run_id", ""),
                "generated_senses_en": senses,
                "matching_sense_id": "",
                "coverage_score_0_1_2": "",
                "error_type": "",
                "reviewer_notes": "",
                "generated_senses_zh": " | ".join(
                    f"{sense.get('sense_id', f'S{number}')}: {sense.get('definition_zh', '')}"
                    for number, sense in enumerate(entry["senses"], start=1)
                ),
                "reference_status": "entered" if row["meaning_zh"].strip() else "pending",
            })
    print(f"Created {len(annotation_rows)} {args.split} scoring rows in {output}")
    print("Human reviewers must fill matching_sense_id, coverage_score_0_1_2, and error notes.")
    if args.template:
        print("PREVIEW ONLY: finish the separate reference sheet, then rerun without --template before scoring.")


if __name__ == "__main__":
    main()
