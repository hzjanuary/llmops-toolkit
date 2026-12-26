# Offline Vietnamese lexical judge: paired noise study

Does the default offline lexical-subset score stay useful as a diagnostic when
Vietnamese source text loses diacritics or contains character corruption?
Can an optional accent-folded input rescue word overlap without hiding errors?

## Protocol

Evaluator source: [c91e356](https://github.com/hzjanuary/llmops-toolkit/tree/c91e356d442d82dfc8098a7180bb604792079324),
using the unchanged `src/eval.rs` and `Cargo.lock`.

The benchmark invokes the real local CLI with `eval --dataset` (not
`--judge`). The input is 16 author-labeled synthetic examples (four literal
supported, four supported paraphrases, four contradictions, four unsupported)
plus a punctuation-only abstention probe. No customer text, external
dataset, model download, or inference API is used. The examples are licensed
with this code under MIT; there is no independent annotation or crowd label.

Each condition uses the same examples and labels: clean, context diacritics
removed, fixed character-level context corruption as an OCR **proxy**,
diacritics removed from both fields as a preprocessing ablation, NFD
context versus NFC answer, and NFC repair of the NFD context. The gold label always refers to the original
passage, not the possibly ambiguous corrupted spelling. There is no model or
ranking comparison: the application emits a binary score or abstains for each
row. We report TP/TN/FP/FN, coverage, accuracy counting unexpected
abstention as incorrect, supported-answer recall, false positive rate, and the
CLI score mean, which is not accuracy.

```sh
cargo fetch --locked  # one-time dependency setup, if not cached
cargo build --locked --offline
python3 scripts/benchmark_vietnamese_eval.py \
  --binary target/debug/llmops-toolkit \
  --output /tmp/llmops-vi-study-unique.json
```

Use Python 3.12+ and a fresh output path. The script verifies the CLI method, dataset digest and
row ordering, repeats the clean condition verbatim, and removes the current
and legacy LLMOps variables and OpenAI key from the child environment. The
benchmark makes no change to the evaluator, database, proxy or provider gates.

## Observed results

Measured on Linux x86_64 with Rust 1.99.0 and Python 3.12.16 using
`cargo build --locked --offline` and two runs of the command above (exit 0;
byte-identical JSON). The [ordered results and input hashes][results] include
the abstention control.

Result file SHA-256: `6427ec3f604831efa7ab31fa217221cc27c890191f6573b7c8db0f2b9ce6d467`.

| Condition | TP | TN | FP | FN | Supported recall | Accuracy | CLI mean |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Clean | 4 | 4 | 4 | 4 | 50% | 50.00% | 0.5000 |
| Context without diacritics | 0 | 8 | 0 | 8 | 0% | 50.00% | 0.0000 |
| Character corruption (OCR proxy) | 0 | 8 | 0 | 8 | 0% | 50.00% | 0.0000 |
| Both fields accent-folded | 4 | 3 | 5 | 4 | 50% | 43.75% | 0.5625 |
| NFD context vs. NFC answer | 0 | 8 | 0 | 8 | 0% | 50.00% | 0.0000 |
| NFD context repaired to NFC | 4 | 4 | 4 | 4 | 50% | 50.00% | 0.5000 |

All conditions scored 16/16 labeled records and abstained on the expected
punctuation-only probe. Overall accuracy alone hides collapse to an
all-negative prediction in this balanced fixture. Even on clean text, four
paraphrases fail and four contradictions pass. Folding both fields recovers
literal overlap but adds a false positive by conflating `cầm` and `cấm`.
NFC repair recovers the clean baseline only for canonically equivalent text;
it does not repair accents or characters actually lost during OCR.

This is a small, deliberately challenging synthetic diagnostic. It is
not an OCR accuracy estimate, a model score, or independent human
faithfulness validation. The next evaluation should use a larger, independently
reviewed set and a held-out OCR split before changing the application.

[results]: ../validation/VI-LEXICAL-EVAL-results.json
