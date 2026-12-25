# Day 12 · OCR fallback comparison · 25 December 2026

**Keep this version experimental.** It removed the observed false alarms but missed a planted subtotal mismatch. It fails the goal of preserving Day 11 recall. Do not deploy it automatically or relax the [selection criteria](baseline.md).

| Clean validation | [Day 11](browser-v1.md) | Day 12 |
|---|---:|---:|
| Exact fields | 1,656 / 1,832 (90.39%) | 1,674 / 1,832 (91.38%) |
| Report IDs | 16 / 38 | 34 / 38 |
| Planted fixes with exact evidence | 20 / 20 | 19 / 20 |
| Clean claims with false fixes | 6 / 22 | 0 / 22 |
| Unmatched fixes | 12 | 0 |
| Verification prompts | 25 | 31 |
| Wrong links | 0 | 0 |
| Contract-valid pages | 166 / 166 | 166 / 166 |

Day 12 scored 795 / 916 fields on Indigo and 879 / 916 on Saffron. The entire field improvement came from report IDs. Patient names remained at 146 / 166, encounter IDs at 143 / 166 and bill totals at 40 / 40. Gold-type and native-routed scores agreed.

## What changed

The [JavaScript fallback](../app/probe/fallback.mjs) accepts a unique same-page token with an expected identifier prefix when the label parser has no conflicting reading. Multiple tokens, malformed readings and conflicts require review. It never fills a field from a different page. A stray valid-looking token could still be misattributed.

An independent pixel check estimates row count from ink bands at expected price-column positions on upright invoices. It filters narrow grid lines. The [claim safeguards](../ml/fallback.py) request verification if a count is unavailable or conflicts with parsed rows. They withhold a subtotal fix in that case but still check independently printed summary arithmetic. Close identity disagreements and a missing report with another possible report present also go to verification. Similarity cannot establish identity. These checks assume a confirmed encounter, complete document inventory and additive invoice semantics for the synthetic fixtures.

Development used train transcripts, clean images and deliberately damaged examples. Day 11 error analysis informed the design. The first validation preflight failed before scoring because the request key was used as a page filename. The corrected join verifies the key inventory, page IDs, transcript hashes and image bytes. Settings were frozen before scoring in a separate directory. No adjustments followed validation.

## Decision evidence

The row check requested review on all 21 Indigo claims and no Saffron claims. Only 8 reviewed claims had fewer parsed rows than gold. The missed Indigo subtotal fix went to verification. The safeguard is too dependent on layout. For a future version, test column discovery from printed headers and row-level evidence on additional training fixtures before comparing again. Do not tune against these validation examples.

Paired differences use Day 12 minus Day 11 in proportions. Family resampling follows the frozen protocol. The accuracy interval includes zero. Recall regressed. The two validation families and reused OCR transcripts limit generalisation.

| Measure | Difference | Lower | Upper |
|---|---:|---:|---:|
| Accuracy | 0.009825327510917026 | 0.0 | 0.019650655021834162 |
| Recall | -0.050000000000000044 | -0.09999999999999998 | 0.0 |
| False alarm rate | -0.2727272727272727 | -0.45454545454545453 | -0.09090909090909091 |

## Reproduction

Use the project Python environment and Node. The comparison runs browser-compatible parsing in Node against archived Tesseract text and clean invoice pixels. It does not rerun recognition, measure fresh browser latency or change the existing browser interface.

```sh
python -m ml.replay
python -m ml.ocr_review
python -m ml.fallback practice
python -m ml.fallback_review
python -m unittest discover -s tests -v
node --test app/probe/*.test.mjs
```

The local inputs are the original clean snapshot, Day 11 validation outputs and filtered training transcripts. In a fresh approved workspace, `python -m ml.fallback validate` creates `runs/ocr-v2-final/` once. The review command checks the pinned report, repeats parsing and verifies saved outputs. Preserve source line endings, Node and OpenCV versions for byte checks.

Report SHA-256 `2e20341589eda8a7bbe65e57cff5c8ff1ffeba649f9bb6333d8e8588a878e08f`. Parent and Day 11 reports replayed unchanged. The holdout stayed sealed. No training or cloud services were used.
