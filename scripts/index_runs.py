#!/usr/bin/env python3
"""Index saved runs without changing model outputs or judging their meanings."""

import argparse
import csv
import json
from pathlib import Path

from experiment_paths import run_experiment


ROOT = Path(__file__).resolve().parent.parent
COLUMNS = ["experiment", "method", "run_id", "planned_words", "saved_words",
           "entry_status", "num_ctx", "max_revisions", "model", "lexicon_path", "config_path"]


def index_run(root, folder):
    config_path = folder / "config.json"
    lexicon = folder / "lexicon.jsonl"
    try:
        config = json.loads(config_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        config = {}
    planned = config.get("words", [])
    names = {word for word in planned if isinstance(word, str)}
    experiment = run_experiment(config)
    entries = []
    malformed = False
    if lexicon.exists():
        for line in lexicon.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            try:
                entry = json.loads(line)
                if not isinstance(entry, dict) or not isinstance(entry.get("word"), str):
                    malformed = True
                else:
                    entries.append(entry["word"])
            except json.JSONDecodeError:
                malformed = True  # A still-running write may be incomplete; this is not a failure verdict.
    saved = set(entries)
    if malformed or len(entries) != len(saved):
        status = "check_entries"
    elif not saved:
        status = "no_entries"
    elif names and saved == names:
        status = "complete_entries"
    else:
        status = "partial_entries"
    method = folder.parent.name
    revisions = config.get("max_revisions", "")
    if config.get("method") == "agent" and revisions in (1, 2):
        method += f"_{revisions}rev"
    model_info = config.get("model_info") or {}
    return {
        "experiment": experiment, "method": method, "run_id": folder.name,
        "planned_words": len(names), "saved_words": len(saved), "entry_status": status,
        "num_ctx": config.get("options", {}).get("num_ctx", ""),
        "max_revisions": revisions,
        "model": model_info.get("name") or model_info.get("id") or config.get("requested_model", ""),
        "lexicon_path": str(lexicon.relative_to(root)),
        "config_path": str(config_path.relative_to(root)),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--out", type=Path, default=Path("outputs/run_index.csv"))
    args = parser.parse_args()
    root = args.root.resolve()
    output = args.out if args.out.is_absolute() else root / args.out
    rows = [index_run(root, path.parent) for path in sorted((root / "outputs").glob("*/*/config.json"))]
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_name(output.name + ".tmp")
    with temporary.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(output)
    print(f"Indexed {len(rows)} saved runs in {output}")
    print("Entry completeness is not semantic correctness. Partial/empty directories may be earlier interrupted runs.")


if __name__ == "__main__":
    main()
