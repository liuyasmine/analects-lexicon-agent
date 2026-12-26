#!/usr/bin/env python3
"""Summarize human 0/1/2 scores on the same reference occurrences; no model calls."""

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

from prepare_scoring import read_table


COLUMNS = ["method", "evaluated_words", "test_occurrences", "score_2", "score_1",
           "score_0", "exact_coverage", "total_points", "max_points"]


def metrics(method, rows):
    counts = Counter(int(row["coverage_score_0_1_2"]) for row in rows)
    n = len(rows)
    return {"method": method, "evaluated_words": len({row["word"] for row in rows}),
            "test_occurrences": n, "score_2": counts[2], "score_1": counts[1],
            "score_0": counts[0], "exact_coverage": counts[2] / n if n else "",
            "total_points": 2 * counts[2] + counts[1] if n else "",
            "max_points": 2 * n if n else ""}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scores", type=Path, nargs="+", required=True,
                        help="Completed scoring CSV files, one per method")
    parser.add_argument("--targets", type=Path, help="Optional full target list, including words without test examples")
    parser.add_argument("--out", type=Path, required=True, help="New comparison CSV path")
    args = parser.parse_args()
    batches = []
    expected_reference = None
    methods = set()
    for path in args.scores:
        rows = read_table(path)
        if not rows:
            raise ValueError(f"Empty scoring table: {path}")
        method_names = {row["method"] for row in rows}
        if len(method_names) != 1:
            raise ValueError(f"Expected exactly one method in {path}")
        method = next(iter(method_names))
        if method in methods:
            raise ValueError(f"Duplicate method label: {method}")
        methods.add(method)
        reference = {}
        for row in rows:
            example_id = row["example_id"]
            if example_id in reference:
                raise ValueError(f"Duplicate occurrence: {example_id}")
            if not row["reference_meaning_zh"].strip() or row.get("reference_status") == "pending":
                raise ValueError(f"Reference meaning is not ready: {example_id}")
            score = row["coverage_score_0_1_2"].strip()
            if score not in {"0", "1", "2"}:
                raise ValueError(f"Fill a score of 0, 1 or 2 for {example_id} in {path}")
            if score != "0" and not row["matching_sense_id"].strip():
                raise ValueError(f"Enter the matching model sense ID for {example_id}")
            reference[example_id] = tuple(row[field] for field in
                ("word", "passage_id", "marked_zh", "translation_en", "reference_meaning_zh", "bnu_sense_id"))
        if expected_reference is not None and reference != expected_reference:
            raise ValueError("Compare the same occurrence IDs and reference meanings across all methods.")
        expected_reference = reference
        batches.append((method, rows))

    words = (json.loads(args.targets.read_text(encoding="utf-8"))["words"] if args.targets
             else sorted({row["word"] for row in batches[0][1]}))
    word_output = args.out.with_name(args.out.stem + "_by_word.csv")
    if args.out.exists() or word_output.exists():
        raise FileExistsError("A summary already exists; choose a new --out filename.")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(metrics(method, rows) for method, rows in batches)
    with word_output.open("x", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["word"] + COLUMNS)
        writer.writeheader()
        for method, rows in batches:
            for word in words:
                writer.writerow({"word": word, **metrics(method, [row for row in rows if row["word"] == word])})
    print(f"Created {args.out} and {word_output}")
    print("exact_coverage = number of score-2 rows / scored occurrences; no semantic score is inferred.")


if __name__ == "__main__":
    main()
