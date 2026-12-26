# Main experiment: target selection

1. Read the frozen construction-set Chinese text and the reference word-ID, form and sense-ID columns only.
2. Remove section labels and parenthetical notes for counting. Apply OpenCC t2s per character, and strip numeric reading suffixes from reference forms.
3. Exclude the pilot targets 道 and 信. Require at least eight construction chapters and two distinct reference (word_id, sense_id) pairs: 73 candidates.
4. Sort by construction chapter frequency descending, then normalized character Unicode ascending. Use rank groups 1–24, 25–48 and 49–73.
5. Use one Python random.Random(42) generator to draw ten from each group in that order. Present the selected list in candidate-rank order.
6. Use the source form with the highest chapter count; break ties by Unicode. Preserve source/reference variants in candidates.csv.

Eight chapters is a pragmatic availability threshold matched to the existing retrieval ceiling, not an empirically optimized setting. Reference sense counts do not prove that every target has two verified senses in The Analects.

This protocol was fixed after an earlier qualitative exploration; it is not an original preregistration. The original protocol identifier, rule30_v1, is retained for provenance. See manifest.json for inputs, software versions and the selected list.
