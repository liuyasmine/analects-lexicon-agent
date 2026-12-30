#!/usr/bin/env python3
"""Prepare occurrence, reference-annotation and BNU candidate CSVs."""

import argparse
import csv
import hashlib
import json
import random
import re
from collections import Counter
from pathlib import Path

from experiment_paths import canonical_experiment


OCCURRENCE_COLUMNS = [
    "example_id", "word", "passage_id", "occurrence_no", "char_offset_0_based",
    "marked_zh", "translation_en", "source_quality", "source_url",
]
ANNOTATION_COLUMNS = OCCURRENCE_COLUMNS + [
    "bnu_sense_id", "meaning_zh", "notes_zh",
]
BNU_COLUMNS = [
    "word", "word_id", "sense_id", "part_of_speech", "gloss_zh",
    "bnu_example_zh", "bnu_frequency",
    "bnu_word_form", "reading", "source_row",
]


def project_path(root, value):
    """Resolve user-supplied paths relative to the project."""
    path = Path(value)
    return path if path.is_absolute() else root / path


def evaluation_directory(root, split, targets_path):
    """Keep development and test sheets within their experiment directory."""
    stage = json.loads(targets_path.read_text(encoding="utf-8")).get("stage", targets_path.stem)
    return root / "evaluation" / canonical_experiment(stage) / split


def sha256(path):
    """Record the exact input versions used for annotation."""
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_jsonl(path):
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def split_occurrences(split_rows, discovery_rows, other_rows, words, split):
    """Find target occurrences while preserving offsets in the original text."""
    split_ids = [row["passage_id"] for row in split_rows]
    discovery_ids = {row["passage_id"] for row in discovery_rows}
    other_ids = {row["passage_id"] for row in other_rows}
    if len(split_ids) != len(set(split_ids)):
        raise ValueError(f"The {split} split contains duplicate passage IDs.")
    if discovery_ids.intersection(split_ids) or other_ids.intersection(split_ids):
        raise ValueError(f"The {split} split overlaps another split.")
    if any(row.get("split") != split for row in split_rows):
        raise ValueError(f"A {split} row has an unexpected split label.")

    occurrences = []
    for word in words:
        for row in sorted(split_rows, key=lambda item: item["passage_id"]):
            zh = row["zh"]
            # Exclude section labels and parenthetical notes while retaining original character offsets.
            searchable = re.sub(r"【[^】]*】|\([^)]*\)|（[^）]*）",
                                lambda match: " " * len(match.group()), zh)
            for number, match in enumerate(re.finditer(re.escape(word), searchable), start=1):
                start, end = match.span()
                occurrences.append({
                    "example_id": f"{row['passage_id']}_{word}_{number:02d}",
                    "word": word,
                    "passage_id": row["passage_id"],
                    "occurrence_no": number,
                    "char_offset_0_based": start,
                    "marked_zh": zh[:start] + "⟦" + zh[start:end] + "⟧" + zh[end:],
                    "translation_en": row["en"],
                    "source_quality": row.get("quality", ""),
                    "source_url": row.get("source", ""),
                })
    return occurrences


def bnu_candidates(path, words, aliases=None):
    """Export possible senses without treating them as gold labels."""
    try:
        from openpyxl import load_workbook
    except ImportError as error:
        raise RuntimeError("Install the evaluation dependency: python3 -m pip install -r requirements.txt") from error

    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        if "义项表" not in workbook.sheetnames:
            raise ValueError("The BNU workbook has no 义项表 sheet; check its version.")
        sheet = workbook["义项表"]
        rows = sheet.iter_rows(values_only=True)
        header = next(rows)
        if tuple(header[:6]) != ("词语id", "词形", "义项_id", "读音", "词性", "义项"):
            raise ValueError("Unexpected BNU sense-table columns; check the workbook version.")
        candidates = []
        aliases = aliases or {}
        # Reuse the recorded script-variant and numbered-reading mappings.
        target_by_form = {form: word for word in words
                          for form in aliases.get(word, [word])}
        for source_row, row in enumerate(rows, start=2):
            if row[1] in target_by_form:
                candidates.append({
                    "word": target_by_form[row[1]],
                    "word_id": row[0] or "",
                    "sense_id": row[2] or "",
                    "part_of_speech": row[4] or "",
                    "gloss_zh": row[5] or "",
                    "bnu_example_zh": row[7] or "",
                    "bnu_frequency": row[8] or "",
                    "bnu_word_form": row[1],
                    "reading": row[3] or "",
                    "source_row": source_row,
                })
        return candidates
    finally:
        workbook.close()


def write_csv(path, columns, rows):
    """Create a new CSV; never overwrite a human-edited sheet."""
    with path.open("x", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def sample_occurrences(occurrences, words, maximum, seed):
    """Sample up to maximum occurrences per word without using model results."""
    if maximum is None:
        return occurrences
    rng = random.Random(seed)
    selected_ids = set()
    for word in words:
        candidates = [row for row in occurrences if row["word"] == word]
        selected_ids.update(row["example_id"] for row in rng.sample(candidates, min(maximum, len(candidates))))
    return [row for row in occurrences if row["example_id"] in selected_ids]


def reference_mapping(root, targets_path, bnu_path):
    """Read the selected experiment's saved reference-form mappings."""
    stage = json.loads(targets_path.read_text(encoding="utf-8")).get("stage", targets_path.stem)
    mapping_path = root / "evaluation" / canonical_experiment(stage) / "selection/manifest.json"
    if mapping_path.exists():
        record = json.loads(mapping_path.read_text(encoding="utf-8"))
        aliases = record["reference_aliases"]
        reference_hash = record["input_sha256"]["bnu_workbook.xlsx"]
    else:
        return {}, None
    words = json.loads(targets_path.read_text(encoding="utf-8"))["words"]
    if set(words).intersection(aliases) and sha256(bnu_path) != reference_hash:
        raise ValueError("Reference workbook changed; check the saved reference-form mappings.")
    return aliases, mapping_path


def main():
    """Save an auditable reference sheet for joint human review."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent,
                        help="Project directory; defaults to the script's parent project")
    parser.add_argument("--split", choices=("dev", "test"), default="test",
                        help="Which fixed split to prepare; defaults to test for compatibility")
    parser.add_argument("--out", type=Path,
                        help="Output directory; defaults to the selected experiment and split")
    parser.add_argument("--targets", type=Path, default=Path("data/splits/target_words_main_30.json"),
                        help="Target list; current experiment: data/splits/target_words_main_30.json")
    parser.add_argument("--max-per-word", type=int,
                        help="Optional number of sampled occurrences per word; default: all")
    parser.add_argument("--seed", type=int, default=42, help="Sampling seed; default: 42")
    args = parser.parse_args()
    root = args.root.resolve()
    if args.max_per_word is not None and args.max_per_word < 1:
        parser.error("--max-per-word must be positive")
    targets_path = project_path(root, args.targets)
    output = project_path(root, args.out) if args.out else evaluation_directory(root, args.split, targets_path)

    split_path = root / "data/splits" / f"{args.split}.jsonl"
    other_split = "test" if args.split == "dev" else "dev"
    other_path = root / "data/splits" / f"{other_split}.jsonl"
    discovery_path = root / "data/splits/discovery.jsonl"
    bnu_path = root / "data/raw/1113_icip_ancient_chinese_annotation_corpus.xlsx"
    words = json.loads(targets_path.read_text(encoding="utf-8"))["words"]
    if not words or len(words) != len(set(words)):
        raise ValueError("Target words must be a nonempty list without duplicates.")
    occurrences = split_occurrences(read_jsonl(split_path), read_jsonl(discovery_path),
                                    read_jsonl(other_path), words, args.split)
    if not occurrences:
        raise ValueError(f"No target occurrences in {args.split}")
    selected = sample_occurrences(occurrences, words, args.max_per_word, args.seed)
    aliases, mapping_path = reference_mapping(root, targets_path, bnu_path)
    candidates = bnu_candidates(bnu_path, words, aliases)

    files = [
        f"{args.split}_occurrences.csv", "reference_annotations.csv", "bnu_candidate_senses.csv",
        "manifest.json",
    ]
    if any((output / name).exists() for name in files):
        raise FileExistsError(f"An evaluation file already exists in {output}; choose another --out directory.")
    output.mkdir(parents=True, exist_ok=True)
    write_csv(output / files[0], OCCURRENCE_COLUMNS, occurrences)
    blank_annotations = [{**row, **{column: "" for column in ANNOTATION_COLUMNS[len(OCCURRENCE_COLUMNS):]}}
                         for row in selected]
    write_csv(output / files[1], ANNOTATION_COLUMNS, blank_annotations)
    write_csv(output / files[2], BNU_COLUMNS, candidates)
    manifest = {
        "purpose": "One joint human-review template; no automatic sense labels and no model access",
        "split": args.split,
        "target_words": words,
        "occurrences_by_word": dict(Counter(row["word"] for row in occurrences)),
        "selected_occurrences_by_word": {word: sum(row["word"] == word for row in selected) for word in words},
        "words_without_occurrences": [word for word in words if not any(row["word"] == word for row in occurrences)],
        "selected_example_ids": [row["example_id"] for row in selected],
        "sampling": {"method": "all" if args.max_per_word is None else "per_word_random",
                     "max_per_word": args.max_per_word, "seed": args.seed},
        "targets_file": str(targets_path.relative_to(root)) if targets_path.is_relative_to(root) else str(targets_path),
        "bnu_candidates_by_word": dict(Counter(row["word"] for row in candidates)),
        "input_sha256": {
            targets_path.name: sha256(targets_path),
            f"{args.split}.jsonl": sha256(split_path),
            f"{other_split}.jsonl": sha256(other_path),
            "discovery.jsonl": sha256(discovery_path),
            "bnu_workbook.xlsx": sha256(bnu_path),
        },
    }
    if set(words).intersection(aliases):
        manifest["reference_mapping_sha256"] = sha256(mapping_path)
    (output / files[3]).write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Saved {len(selected)} annotation rows and BNU candidates to {output}")
    if manifest["words_without_occurrences"]:
        print("No held-out occurrences (not zero scores): " + ", ".join(manifest["words_without_occurrences"]))


if __name__ == "__main__":
    main()
