"""Current experiment names and compatibility with preserved historical run metadata."""

from pathlib import Path


MAIN = "main_30_chars"
PILOT = "pilot_2_chars"
TARGET_FILES = {
    MAIN: "target_words_main_30.json",
    PILOT: "target_words_pilot_2.json",
}
LEGACY_NAMES = {"rule30": MAIN, "pilot": PILOT, "two_word_pilot": PILOT}

# These are the four main comparison conditions. Two revisions remain pilot history only.
METHODS = [
    {"id": "gpt5_direct", "en": "GPT-5 — Direct Generation", "zh": "GPT-5直接生成", "short": "E1"},
    {"id": "qwen_direct", "en": "Qwen — Direct Generation", "zh": "Qwen直接生成", "short": "E2"},
    {"id": "qwen_fixed_retrieval", "en": "Qwen — Fixed Retrieval", "zh": "Qwen固定检索后生成", "short": "E3"},
    {"id": "qwen_agent_1rev", "en": "Qwen Agent — Up to 1 Revision", "zh": "Qwen智能体（最多修订1次）", "short": "E4"},
]
CURATED_METHODS = [
    {"id": "post_test_curated_e3", "en": "Post-test human-curated E3",
     "zh": "测试后人工修订词典（基于E3）", "short": "Curated", "post_test": True},
]
PILOT_ONLY_METHODS = [
    {"id": "qwen_agent_2rev", "en": "Historical Pilot — Up to 2 Revisions",
     "zh": "预实验历史：最多修订2次", "short": "", "history_only": True},
]


def methods_for(experiment):
    return METHODS + (CURATED_METHODS if experiment == MAIN else PILOT_ONLY_METHODS)


def canonical_experiment(name):
    return LEGACY_NAMES.get(name, name)


def run_experiment(config):
    """Interpret old filenames without rewriting the original experiment logs."""
    target_file = Path(str(config.get("targets_file", ""))).name
    if target_file in {TARGET_FILES[MAIN], "target_words_rule30.json"}:
        return MAIN
    if target_file in {TARGET_FILES[PILOT], "target_words.json"}:
        return PILOT
    if target_file == "target_words_expanded.json":
        return "legacy30"
    words = set(config.get("words", []))
    if words and words <= {"道", "信"}:
        return PILOT
    return "other"
