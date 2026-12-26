#!/usr/bin/env python3
"""Prepare human sense and citation review sheets from generated lexicons.

This script does not judge meanings or call a model. It reads only the supplied
lexicon files and the discovery split for cited source passages. Each sheet is
created exclusively, so an existing human review cannot be overwritten.
"""

import argparse
import csv
import json
import re
from pathlib import Path


DEFAULT_ROOT = Path(__file__).resolve().parent.parent
SENSE_COLUMNS = [
    "method", "word", "run_id", "sense_id", "definition_zh", "definition_en",
    "evidence_passage_ids", "sense_correct_0_1", "sense_error_type", "reviewer_notes",
]
CITATION_COLUMNS = [
    "method", "word", "run_id", "sense_id", "definition_zh", "definition_en",
    "passage_id", "passage_zh", "passage_en", "source_quality",
    "supports_sense_0_1", "reviewer_notes",
]


def read_jsonl(path):
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def project_path(root, value):
    path = Path(value)
    return path if path.is_absolute() else root / path


def write_csv(path, columns, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT,
                        help="Project directory; defaults to the script's parent project")
    parser.add_argument("--lexicon", action="append", required=True,
                        help="One lexicon.jsonl path; repeat for runs with different words")
    parser.add_argument("--method", required=True, help="Label, for example agent_1rev")
    parser.add_argument("--out-dir", default="evaluation/pilot_2_chars/dev",
                        help="Directory for the two review CSVs")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_]+", args.method):
        parser.error("--method must contain only letters, digits, or underscores")

    root = args.root.resolve()
    discovery = {row["passage_id"]: row for row in read_jsonl(root / "data/splits/discovery.jsonl")}
    if any(row.get("split") != "discovery" for row in discovery.values()):
        raise ValueError("The source file contains a non-discovery passage.")
    entries = [entry for value in args.lexicon for entry in read_jsonl(project_path(root, value))]
    words = [entry["word"] for entry in entries]
    if len(words) != len(set(words)):
        raise ValueError("Multiple entries for the same word; select one run per word.")

    sense_rows, citation_rows = [], []
    for entry in entries:
        shown_ids = set(entry.get("evidence_passage_ids", []))
        if not shown_ids <= discovery.keys():
            raise ValueError(f"Entry for {entry['word']} cites a non-discovery passage.")
        for sense in entry["senses"]:
            cited_ids = sense.get("evidence_passage_ids")
            if not isinstance(cited_ids, list) or not cited_ids or not set(cited_ids) <= shown_ids:
                raise ValueError(f"Missing or unshown sense evidence for {entry['word']} {sense.get('sense_id')}.")
            common = {
                "method": args.method, "word": entry["word"], "run_id": entry["run_id"],
                "sense_id": sense["sense_id"], "definition_zh": sense["definition_zh"],
                "definition_en": sense["definition_en"],
            }
            sense_rows.append({
                **common, "evidence_passage_ids": " | ".join(cited_ids),
                "sense_correct_0_1": "", "sense_error_type": "", "reviewer_notes": "",
            })
            for passage_id in cited_ids:
                passage = discovery[passage_id]
                citation_rows.append({
                    **common, "passage_id": passage_id,
                    "passage_zh": passage["zh"], "passage_en": passage["en"],
                    "source_quality": passage.get("quality", ""),
                    "supports_sense_0_1": "", "reviewer_notes": "",
                })

    output = project_path(root, args.out_dir)
    sense_path = output / f"sense_review_{args.method}.csv"
    citation_path = output / f"citation_review_{args.method}.csv"
    if sense_path.exists() or citation_path.exists():
        raise FileExistsError("A review sheet already exists; choose a different --method or --out-dir.")
    write_csv(sense_path, SENSE_COLUMNS, sense_rows)
    write_csv(citation_path, CITATION_COLUMNS, citation_rows)
    print(f"Created {len(sense_rows)} sense rows in {sense_path}")
    print(f"Created {len(citation_rows)} citation rows in {citation_path}")
    print("Human reviewers must score correctness and semantic support; valid IDs alone are insufficient.")


if __name__ == "__main__":
    main()
