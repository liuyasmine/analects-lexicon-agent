#!/usr/bin/env python3
"""Select 30 targets from the fixed 73-character candidate pool.

Use construction chapter counts and reference sense identifiers only.
No model, translations, reference glosses, dev/test text or model scores are used.
"""

import argparse
import csv
import hashlib
import json
import platform
import random
import re
from collections import Counter, defaultdict
from importlib.metadata import version
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
SEED = 42
MIN_CHAPTERS = 8
MIN_REFERENCE_SENSES = 2
EXPECTED_CANDIDATES = 73
STRATA = [("high", 0, 24), ("middle", 24, 48), ("low", 48, 73)]
PER_STRATUM = 10
EXCLUDED = {"道", "信"}
COLUMNS = ["candidate_rank", "word", "normalized_word", "discovery_chapters",
           "surface_chapters", "bnu_candidate_sense_count", "frequency_stratum",
           "selected", "source_forms", "reference_forms"]


def sha256(path):
    """Record input versions in the selection manifest."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def project_path(root, value):
    return value if value.is_absolute() else root / value


def write_json(path, value):
    with path.open("w", encoding="utf-8") as stream:
        stream.write(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def candidate_pool(discovery_path, reference_path):
    """Filter construction characters using chapter counts and BNU IDs."""
    from opencc import OpenCC
    from openpyxl import load_workbook

    converter = OpenCC("t2s")
    cache = {}

    def normalized(text):
        if text not in cache:
            cache[text] = converter.convert(text)
        return cache[text]

    chapters = Counter()
    surface_chapters = Counter()
    forms = defaultdict(set)
    passage_ids = set()
    with discovery_path.open(encoding="utf-8") as stream:
        for line in stream:
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("split") != "discovery" or row["passage_id"] in passage_ids:
                raise ValueError("Discovery chapters must have unique IDs and split='discovery'.")
            passage_ids.add(row["passage_id"])
            # Remove section labels and parenthetical notes for counting only.
            text = re.sub(r"【[^】]*】|\([^)]*\)|（[^）]*）", "", row["zh"])
            chars = set(re.findall(r"[\u3400-\u9fff]", text))
            surface_chapters.update(chars)
            chapters.update({normalized(char) for char in chars})
            for char in chars:
                forms[normalized(char)].add(char)

    # Read reference IDs and forms only; do not inspect glosses or examples for selection.
    sense_ids = defaultdict(set)
    reference_forms = defaultdict(set)
    book = load_workbook(reference_path, read_only=True, data_only=True)
    try:
        sheet = book["义项表"]
        rows = sheet.iter_rows(values_only=True, max_col=3)
        if tuple(next(rows)) != ("词语id", "词形", "义项_id"):
            raise ValueError("Unexpected reference column names; check the workbook version.")
        for word_id, form, sense_id in rows:
            if not form or word_id is None or sense_id is None:
                continue
            # Strip numeric reading suffixes; count distinct (word_id, sense_id) pairs.
            key = normalized(re.sub(r"\d+$", "", str(form)))
            if re.fullmatch(r"[\u3400-\u9fff]", key):
                sense_ids[key].add((str(word_id), str(sense_id)))
                reference_forms[key].add(str(form))
    finally:
        book.close()

    eligible = [key for key, count in chapters.items()
                if key not in EXCLUDED and count >= MIN_CHAPTERS
                and len(sense_ids[key]) >= MIN_REFERENCE_SENSES]
    eligible.sort(key=lambda key: (-chapters[key], key))
    records = []
    for rank, key in enumerate(eligible, start=1):
        # Use the most frequent source form, breaking chapter-frequency ties by Unicode.
        surface = min(forms[key], key=lambda char: (-surface_chapters[char], char))
        records.append({
            "candidate_rank": rank, "word": surface, "normalized_word": key,
            "discovery_chapters": chapters[key], "surface_chapters": surface_chapters[surface],
            "bnu_candidate_sense_count": len(sense_ids[key]),
            "frequency_stratum": "", "selected": 0,
            "source_forms": "、".join(sorted(forms[key])),
            "reference_forms": "、".join(sorted(reference_forms[key])),
        })
    return records, len(passage_ids)


def draw(records):
    """Sample the three fixed rank groups in order using one seeded generator."""
    if len(records) != EXPECTED_CANDIDATES:
        raise ValueError(f"Expected 73 candidates, found {len(records)}; check input versions and normalization.")
    rng = random.Random(SEED)
    for label, start, end in STRATA:
        group = records[start:end]
        for record in group:
            record["frequency_stratum"] = label
        for record in rng.sample(group, PER_STRATUM):
            record["selected"] = 1
    return [record for record in records if record["selected"]]


def main():
    """Save the auditable candidate pool and fixed 30-character draw."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--out", type=Path, default=Path("evaluation/main_30_chars/selection"))
    parser.add_argument("--targets-out", type=Path, default=Path("data/splits/target_words_main_30.json"))
    args = parser.parse_args()
    root = args.root.resolve()
    output = project_path(root, args.out)
    targets_path = project_path(root, args.targets_out)
    discovery = root / "data/splits/discovery.jsonl"
    reference = root / "data/raw/1113_icip_ancient_chinese_annotation_corpus.xlsx"
    files = [output / "candidates.csv", output / "manifest.json", output / "METHOD.md", targets_path]
    records, chapter_count = candidate_pool(discovery, reference)
    selected = draw(records)
    words = [record["word"] for record in selected]
    manifest = {
        "protocol": "rule30_v1", "method": "chapter_frequency_stratified_random",
        "candidate_count": len(records), "selected_count": len(selected),
        "discovery_chapters": chapter_count, "minimum_chapters": MIN_CHAPTERS,
        "minimum_reference_candidate_senses": MIN_REFERENCE_SENSES,
        "excluded_pilot_words": sorted(EXCLUDED), "seed": SEED,
        "sort_order": "normalized chapter frequency descending, then normalized character Unicode ascending",
        "sampling": "Python random.Random(42).sample; high, middle, low in that order; 10 per group",
        "strata": [{"name": label, "rank_start": start + 1, "rank_end": end,
                    "pool_size": end - start, "selected": PER_STRATUM}
                   for label, start, end in STRATA],
        "normalization": "OpenCC t2s, character by character; strip trailing digits from BNU headwords",
        "reference_count_unit": "distinct (word_id, sense_id) within each normalized headword",
        "surface_form_rule": "most discovery chapters among source forms; ties by Unicode",
        "reference_aliases": {record["word"]: record["reference_forms"].split("、") for record in selected},
        "selected_words": words,
        "uses_dev_or_test": False, "uses_model_outputs": False,
        "uses_reference_glosses_or_translation": False,
        "verified_polysemy_in_analects": False,
        "python_version": platform.python_version(),
        "opencc_version": version("opencc-python-reimplemented"),
        "input_sha256": {"discovery.jsonl": sha256(discovery), "bnu_workbook.xlsx": sha256(reference)},
        "script_sha256": sha256(Path(__file__)),
        "history_note": "This explicit sampling rule was introduced after the earlier qualitative 30-character selection; it is a revised protocol, not an original preregistration.",
    }
    output.mkdir(parents=True, exist_ok=True)
    targets_path.parent.mkdir(parents=True, exist_ok=True)
    # The seeded draw is deterministic; reruns replace these derived artifacts.
    with files[0].open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(records)
    write_json(files[1], manifest)
    write_json(targets_path, {"stage": "main_30_chars", "scope": "Analects", "words": words})
    files[2].write_text(
        """# Main experiment: target selection

1. Read the frozen construction-set Chinese text and the reference word-ID, form and sense-ID columns only.
2. Remove section labels and parenthetical notes for counting. Apply OpenCC t2s per character, and strip numeric reading suffixes from reference forms.
3. Exclude the pilot targets 道 and 信. Require at least eight construction chapters and two distinct reference (word_id, sense_id) pairs: 73 candidates.
4. Sort by construction chapter frequency descending, then normalized character Unicode ascending. Use rank groups 1–24, 25–48 and 49–73.
5. Use one Python random.Random(42) generator to draw ten from each group in that order. Present the selected list in candidate-rank order.
6. Use the source form with the highest chapter count; break ties by Unicode. Preserve source/reference variants in candidates.csv.

Eight chapters is a pragmatic availability threshold matched to the existing retrieval ceiling, not an empirically optimized setting. Reference sense counts do not prove that every target has two verified senses in The Analects.

This protocol was fixed after an earlier qualitative exploration; it is not an original preregistration. The original protocol identifier, rule30_v1, is retained for provenance. See manifest.json for inputs, software versions and the selected list.
""", encoding="utf-8"
    )
    print(f"Saved {len(words)} targets and selection audit to {output}")


if __name__ == "__main__":
    main()
