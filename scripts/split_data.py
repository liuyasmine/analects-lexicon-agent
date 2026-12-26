#!/usr/bin/env python3
"""Split the Analects by chapter; run python3 scripts/split_data.py from the project root.

Uses only the Python standard library. Input and output paths are relative to this project.
The same input and configuration produce the same files. Re-running overwrites splits.
Do not change the seed or split rules after evaluation to select a favorable test result.
"""

import hashlib
import json
import random
import re
from collections import defaultdict
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
INPUT = PROJECT_ROOT / "data/processed/parallel_passages.jsonl"
OUTPUT = PROJECT_ROOT / "data/splits"

SEED = 42
DISCOVERY_RATIO = 0.70
DEV_RATIO = 0.15  # The remaining chapters go to the test set.
TARGET_WORDS = ["道", "信"]  # Two-character pilot. Freeze this split before adding targets.
MIN_WORD_CHAPTERS = {"dev": 4, "test": 6}  # Minimum chapter counts, not sense counts.

# These 13 chapters include 14 target-word occurrences previously checked by the team.
# This does not certify every translation, word, or sense in the full chapters.
PILOT_IDS = {
    "LY01.04", "LY01.05", "LY01.07", "LY01.13", "LY02.03", "LY02.22",
    "LY04.08", "LY05.06", "LY07.01", "LY08.13", "LY12.07", "LY14.15",
    "LY15.39",
}
SPLIT_NAMES = ("discovery", "dev", "test")


def chapter_key(text):
    """Identify identical Chinese chapters, ignoring section labels and punctuation."""
    without_section_numbers = re.sub(r"【[^】]*】", "", text)
    return re.sub(r"[^\u3400-\u9fff]", "", without_section_numbers)


def make_split(rows):
    """Group duplicate chapters, then assign each whole group to one split."""
    ids = {row["passage_id"] for row in rows}
    assert len(ids) == len(rows), "Input passage_id values must be unique."
    assert PILOT_IDS <= ids, "Pilot chapters are missing; check the input data version."

    groups = defaultdict(list)
    for row in sorted(rows, key=lambda row: row["passage_id"]):
        groups[chapter_key(row["zh"])].append(row["passage_id"])

    discovery_size = round(len(rows) * DISCOVERY_RATIO)
    dev_size = round(len(rows) * DEV_RATIO)
    quotas = {
        "discovery": discovery_size,
        "dev": dev_size,
        "test": len(rows) - discovery_size - dev_size,
    }
    assigned = {name: [] for name in SPLIT_NAMES}
    remaining_groups = []

    # Keep any exact duplicate of a pilot chapter in the discovery split.
    for group in groups.values():
        if PILOT_IDS.intersection(group):
            assigned["discovery"].extend(group)
        else:
            remaining_groups.append(group)

    random.Random(SEED).shuffle(remaining_groups)

    # Reserve chapters by character occurrence only, without using sense labels or scores.
    # Keep at least four dev and six test chapters per pilot word; do not split groups.
    by_id = {row["passage_id"]: row for row in rows}
    for name, minimum in MIN_WORD_CHAPTERS.items():
        for word in TARGET_WORDS:
            for group in remaining_groups[:]:
                present = sum(word in by_id[pid]["zh"] for pid in assigned[name])
                if present >= minimum:
                    break
                if any(word in by_id[pid]["zh"] for pid in group):
                    assigned[name].extend(group)
                    remaining_groups.remove(group)
            assert sum(word in by_id[pid]["zh"] for pid in assigned[name]) >= minimum, (
                f"Fewer than {minimum} {name} chapters contain {word}; choose another target."
            )

    for group in remaining_groups:
        # Fill discovery, then dev, then test without breaking duplicate groups.
        for name in SPLIT_NAMES:
            if len(assigned[name]) + len(group) <= quotas[name]:
                assigned[name].extend(group)
                break
        else:
            raise ValueError("A duplicate group does not fit the remaining split quotas.")

    for name in SPLIT_NAMES:
        assigned[name].sort()
        assert len(assigned[name]) == quotas[name]
    assert set().union(*(set(v) for v in assigned.values())) == ids
    assert sum(map(len, assigned.values())) == len(ids)
    return assigned, [group for group in groups.values() if len(group) > 1]


def word_counts(rows):
    """Count character occurrences without inferring senses or sense coverage."""
    return {
        word: {
            "chapters": sum(word in row["zh"] for row in rows),
            "occurrences": sum(row["zh"].count(word) for row in rows),
        }
        for word in TARGET_WORDS
    }


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    source_bytes = INPUT.read_bytes()
    rows = [json.loads(line) for line in source_bytes.decode("utf-8").splitlines() if line.strip()]
    assigned, duplicate_groups = make_split(rows)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    counts = {}

    # Preserve source fields; only update split. Never write gold labels into corpus files.
    for name in SPLIT_NAMES:
        selected_ids = set(assigned[name])
        selected = [dict(row, split=name) for row in rows if row["passage_id"] in selected_ids]
        with (OUTPUT / f"{name}.jsonl").open("w", encoding="utf-8") as stream:
            for row in selected:
                stream.write(json.dumps(row, ensure_ascii=False) + "\n")
        counts[name] = {"chapters": len(selected), "target_words": word_counts(selected)}

    write_json(OUTPUT / "splits.json", {
        "seed": SEED,
        "source": "data/processed/parallel_passages.jsonl",
        "source_sha256": hashlib.sha256(source_bytes).hexdigest(),
        "unit": "chapter",
        "ratios": {"discovery": DISCOVERY_RATIO, "dev": DEV_RATIO,
                   "test": round(1 - DISCOVERY_RATIO - DEV_RATIO, 2)},
        "pilot_chapters_in_discovery": sorted(PILOT_IDS),
        "minimum_target_chapters": MIN_WORD_CHAPTERS,
        "duplicate_chapter_groups": duplicate_groups,
        "splits": assigned,
        "counts": counts,
        "notes": [
            "The agent may read discovery.jsonl only; dev tunes the method and test is for final evaluation.",
            "Only identical full chapters after removing labels, punctuation, and spaces were grouped; partial quotations were not detected.",
            "The split was not stratified by BNU sense labels; sense coverage and gold labels require independent review.",
            "Original quality labels were preserved; splitting does not certify text or translation accuracy.",
        ],
    })
    write_json(OUTPUT / "target_words_pilot_2.json", {"stage": "pilot_2_chars", "words": TARGET_WORDS})

    print(f"Created {OUTPUT}")
    for name, count in counts.items():
        detail = "; ".join(f"{word}: {v['chapters']} chapters/{v['occurrences']} occurrences"
                          for word, v in count["target_words"].items())
        print(f"{name}: {count['chapters']} chapters; {detail}")


if __name__ == "__main__":
    main()
