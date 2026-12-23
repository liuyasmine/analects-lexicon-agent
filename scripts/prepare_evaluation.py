#!/usr/bin/env python3
"""Prepare one joint human-annotation sheet from the fixed dev or test split.

No model is called. BNU senses are exported only as candidates, not gold labels.
Run from any directory: python3 scripts/prepare_evaluation.py
Requires openpyxl for reading the supplied BNU .xlsx workbook.
"""

import argparse
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path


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
]


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_jsonl(path):
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def split_occurrences(split_rows, discovery_rows, other_rows, words, split):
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
            for number, match in enumerate(re.finditer(re.escape(word), zh), start=1):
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
    missing = [word for word in words if not any(row["word"] == word for row in occurrences)]
    if missing:
        raise ValueError(f"No {split} occurrences found for: {', '.join(missing)}")
    return occurrences


def bnu_candidates(path, words):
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
        for row in rows:
            if row[1] in words:
                candidates.append({
                    "word": row[1],
                    "word_id": row[0] or "",
                    "sense_id": row[2] or "",
                    "part_of_speech": row[4] or "",
                    "gloss_zh": row[5] or "",
                    "bnu_example_zh": row[7] or "",
                    "bnu_frequency": row[8] or "",
                })
        return candidates
    finally:
        workbook.close()


def write_csv(path, columns, rows):
    with path.open("x", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent,
                        help="Project directory; defaults to the script's parent project")
    parser.add_argument("--split", choices=("dev", "test"), default="test",
                        help="Which fixed split to prepare; defaults to test for compatibility")
    parser.add_argument("--out", type=Path,
                        help="Output directory; defaults to evaluation/dev or evaluation/pilot")
    args = parser.parse_args()
    root = args.root.resolve()
    output = args.out.resolve() if args.out else root / ("evaluation/dev" if args.split == "dev" else "evaluation/pilot")

    targets_path = root / "data/splits/target_words.json"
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
    candidates = bnu_candidates(bnu_path, words)

    files = [
        f"{args.split}_occurrences.csv", "annotations.csv", "bnu_candidate_senses.csv",
        "manifest.json",
    ]
    if any((output / name).exists() for name in files):
        raise FileExistsError(f"An evaluation file already exists in {output}; choose another --out directory.")
    output.mkdir(parents=True, exist_ok=True)
    write_csv(output / files[0], OCCURRENCE_COLUMNS, occurrences)
    blank_annotations = [{**row, **{column: "" for column in ANNOTATION_COLUMNS[len(OCCURRENCE_COLUMNS):]}}
                         for row in occurrences]
    write_csv(output / files[1], ANNOTATION_COLUMNS, blank_annotations)
    write_csv(output / files[2], BNU_COLUMNS, candidates)
    manifest = {
        "purpose": "One joint human-review template; no automatic sense labels and no model access",
        "split": args.split,
        "target_words": words,
        "occurrences_by_word": dict(Counter(row["word"] for row in occurrences)),
        "bnu_candidates_by_word": dict(Counter(row["word"] for row in candidates)),
        "input_sha256": {
            "target_words.json": sha256(targets_path),
            f"{args.split}.jsonl": sha256(split_path),
            f"{other_split}.jsonl": sha256(other_path),
            "discovery.jsonl": sha256(discovery_path),
            "bnu_workbook.xlsx": sha256(bnu_path),
        },
    }
    (output / files[3]).write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Created {len(occurrences)} {args.split}-occurrence rows and {len(candidates)} BNU candidate-sense rows in {output}")
    print("The BNU list is not a gold lexicon. Review each occurrence together before assigning a sense.")


if __name__ == "__main__":
    main()
