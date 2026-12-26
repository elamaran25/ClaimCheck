# Day 13 · Invoice row evidence · 26 December 2026

**Advance to browser integration testing.** The [planned comparison](day13-plan.md) recovered the exact Indigo subtotal discrepancy that Day 12 deferred. All eight claims with incomplete item amounts remained under review. No unsupported subtotal fixes were issued on them.

| clean-v1 validation | [Day 11](browser-v1.md) | [Day 12](fallback-v2.md) | Day 13 |
|---|---:|---:|---:|
| Planted fixes with exact evidence | 20/20 | 19/20 | 20/20 |
| Clean claims with false fixes | 6/22 | 0/22 | 0/22 |
| Unmatched fixes | 12 | 0 | 0 |
| Wrong links | 0 | 0 | 0 |
| Verification prompts | 25 | 31 | 18 |
| Exact fields | 1,656/1,832 | 1,674/1,832 | 1,674/1,832 |
| Contract-valid pages | 166/166 | 166/166 | 166/166 |

## What changed

[Local Chrome](../ml/row_geometry.py) requested word positions from the existing Tesseract.js English worker at page segmentation mode 6. The [offline evaluator](../ml/rows.py) checks page IDs and image hashes, requires agreement with archived text and compares the full Day 12 parse before replacing its row count. It checks printed pagination against the supplied inventory. Day 12 identifier rules and independent total arithmetic remain in place.

The [detector](../app/probe/rows.mjs) locates the table using the quantity, rate and amount header and the subtotal or continuation marker. In training, OCR sometimes skipped light text on a dark header. In that case the detector requires a dense stripe after invoice metadata. It estimates text height, suppresses grid rules and checks visible ink bands against the ordered item tokens, word positions and aligned price columns. Unexplained lines, ambiguous wraps and missing evidence require review. The subtotal value never drives row selection.

Training practice aligned 34 unique invoice images. A report ID mismatch remained in practice (19/20 fixes, one unmatched fix). No identifier rules were adjusted. After practice, commit `15ea9db` was frozen for one validation run. The unchanged scorer agreed on both routing modes. Thirteen claims changed relative to Day 12. The replay checks that unrelated findings remain identical.

| Family | Fields | Fixes | False alarms | Prompts | Complete claims reviewed, Day 12 → 13 | Incomplete claims reviewed, Day 13 |
|---|---:|---:|---:|---:|---:|---:|
| Indigo | 795/916 | 10/10 | 0/11 | 15 | 13/13 → 0/13 | 8/8 |
| Saffron | 879/916 | 10/10 | 0/11 | 3 | 0/21 → 0/21 | None incomplete |

Here completeness means that the ordered item amounts match the gold sequence on each invoice page. Gold is used for scoring only. All eight row reviews involved unmatched text lines. The evaluator counted 14 aligned Indigo and 22 aligned Saffron bill page occurrences. Repeated images share OCR output.

## Paired differences

Candidate minus reference in proportions, rounded to six decimals. Intervals use the [frozen family resampling protocol](baseline.md).

| Reference | Field accuracy [interval] | Recall [interval] | False alarm rate [interval] |
|---|---|---|---|
| Day 11 | 0.009825 [0, 0.019651] | 0 [0, 0] | −0.272727 [−0.454545, −0.090909] |
| Day 12 | 0 [0, 0] | 0.05 [0, 0.10] | 0 [0, 0] |

The recall interval includes zero. These are reused clean synthetic validation families. Printed English labels, upright tables, legible pagination and aligned prices remain assumptions. Ink alone cannot verify digits. Unseen layouts, photos, live browser latency and deployment readiness remain unverified. The browser UI is unchanged. The holdout stayed sealed.

## Reproduction

Use the original project environment and local assets. Preserve source line endings and pinned binaries. In a fresh approved workspace with the earlier runs, use `python -m ml.row_geometry` once for training geometry, then `python -m ml.rows practice`. Only after practice succeeds, `python -m ml.rows validate` creates a fresh ignored `runs/ocr-v3` directory. Existing runs refuse overwrite. For the completed run use these checks.

```sh
python -m unittest discover -s tests -v
node --test app/probe/*.test.mjs
python -m ml.replay
python -m ml.ocr_review
python -m ml.fallback_review
python -m ml.rows replay
```

Replay checks settings, geometry hashes, pages, claim changes and scores without launching OCR. Report SHA-256 `ec20124f72ac99cd51da40e025792bd65fac325dd0b8ebe98a11628c091c1093`. Parent and both previous OCR reports replayed unchanged.
