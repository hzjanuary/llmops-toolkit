# Frozen Vietnamese lexical benchmark: v1 vs NFC v2

This follow-up compares the same six conditions and 17 ordered synthetic records
from the [historical v1 study](vietnamese-lexical-eval.md) (16 labeled, one
punctuation-only abstention). All six serialized dataset SHA-256 values and all
17 labels match across the two reports. The historical result is included
byte-for-byte, not recomputed or overwritten.

## Reproducibility

- v1: archived real CLI result from source
  `c91e356d442d82dfc8098a7180bb604792079324`, originally measured on Linux
  x86_64 with Rust 1.99.0 and Python 3.12.16. The source and result were
  preserved in research PR #7 (head `dd14f525d15b593af24df2fe862b721fa42bc5e5`).
  No fresh v1 full CLI build was made for this comparison.
- v2: main `f6f530cf76bd05e76f68ce8d91c049527ca64684`; exact Git tree
  `9169f750a8136f1f142e1221300016f88b3dfbfd`. The locally built, previously
  verified Rust 1.99.0 Linux x86_64 CLI used this exact source tree
  (local verification commit `3bb72c58126a2beddf0cc9614d261df7446891ca`).
  Executed two full runs, byte-identical, using Python 3.12.16. They contain
  the actual offline CLI's ordered scores; no live model, request, or OCR.
  Local executable SHA-256:
  `a0dfa62cf4bdc54e2522cbc019431321af41d55e2af8ddf9ec5401baf340519c`.

| Result | Evaluator method | SHA-256 |
| --- | --- | --- |
| [Historical v1](../validation/VI-LEXICAL-EVAL-results.json) | lexical_subset_heuristic_v1 | `6427ec3f604831efa7ab31fa217221cc27c890191f6573b7c8db0f2b9ce6d467` |
| [NFC v2](../validation/VI-LEXICAL-EVAL-nfc-v2-results.json) | lexical_subset_heuristic_nfc_v2 | `52b696cafc3769489d78079f0118012e662a626e66e97a8653157787ff80538c` |

Re-run the frozen benchmark with the relevant already-built offline binaries.
The runner checks the CLI method explicitly and refuses a mismatched binary;
omitting `--method` preserves the historical v1 invocation. Output paths must
be new. Build each binary using its recorded source with locked dependencies.

```sh
python3 scripts/benchmark_vietnamese_eval.py \
  --binary /path/to/v1/llmops-toolkit \
  --method lexical_subset_heuristic_v1 \
  --output /tmp/llmops-vi-v1-replay-unique.json
python3 scripts/benchmark_vietnamese_eval.py \
  --binary /path/to/v2/llmops-toolkit \
  --method lexical_subset_heuristic_nfc_v2 \
  --output /tmp/llmops-vi-v2-replay-unique.json
```

## Comparison

| Condition | v1 recall | v2 recall | v1 false positives | v2 false positives |
| --- | ---: | ---: | ---: | ---: |
| Clean | 4/8 (50%) | 4/8 (50%) | 4/8 | 4/8 |
| Context without diacritics | 0/8 | 0/8 | 0/8 | 0/8 |
| OCR character-edit proxy | 0/8 | 0/8 | 0/8 | 0/8 |
| Both fields accent-folded | 4/8 (50%) | 4/8 (50%) | 5/8 | 5/8 |
| NFD context vs. NFC answer | 0/8 | 4/8 (50%) | 0/8 | 4/8 |
| NFD context repaired to NFC | 4/8 (50%) | 4/8 (50%) | 4/8 | 4/8 |

The NFC-v2 evaluator restores the entire clean score vector when context
normalization differs from the answer, including existing false positives
from contradictions. This is canonical-match recovery, not improved semantic
faithfulness. Accent-sensitive negative row 16 (`cầm` versus `cấm`) remains
rejected in the clean and NFD/NFC conditions, and is incorrectly accepted
only under the deliberate both-fields accent-folding ablation (as in v1).
Diacritic loss and controlled character corruption remain unrepaired. Both
versions score every labeled record and abstain once on punctuation. Clean
accuracy remains 8/16 (50%); strong evidence beyond this small synthetic
fixture requires independently reviewed, held-out datasets.
