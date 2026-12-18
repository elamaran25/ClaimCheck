# Day 8 · Development dataset audit · 18 December 2026

**Proceed to the Day 9 scoring harness. Hold training and scoring of unreviewed camera views.** The synthetic fixtures support deterministic development checks. Gate B remains open.

## Reproduce

Use the existing pinned environment and default runs in the [truth](truth-dev.md), [print](print-dev.md) and [photo](photo-dev.md) cards. If absent, run the generators in that order with their defaults. From the repository root run

```sh
python -m data.audit
python -m unittest discover -s tests -v
```

The audit targets the reviewed photo manifest digest and its exact parents. A different codec build may require a separately reviewed snapshot. It enumerates manifest members only. The reserved registry entries remain placeholders. No test content was accessed or generated.

## Coverage

| Unit | Train | Validation |
|---|---:|---:|
| Families and claims per family | Lotus 21, Cedar 21 | Indigo 21, Saffron 21 |
| Claims | 42 | 42 |
| Controls including continuations / altered claims | 22 / 20 | 22 / 20 |
| PDFs / pages | 164 / 166 | 164 / 166 |
| Bill / prescription / discharge / report pages | 44 / 42 / 42 / 38 | 44 / 42 / 42 / 38 |
| Date order / bill sum findings | 6 / 6 | 6 / 6 |
| Identity / missing paper / please verify | 4 / 4 / 2 | 4 / 4 / 2 |
| Clean / mild / moderate / severe JPEGs | 166 / 166 / 166 / 166 | 166 / 166 / 166 / 166 |
| Newly masked / requiring review | 166 / 498 | 166 / 498 |
| Exact JPEG pairs / other visually similar pairs | 58 / 1,467 | 58 / 1,450 |

Findings count ledger entries and can co-occur. The missing-report cases reduce report coverage. The small vocabulary, sparse forms, shared identifiers within claims and repeated page layouts limit generalisation. The views are related observations.

## Integrity and duplication

Saved claims, PDFs, manifests and font notice matched the default rebuild or pinned digest. Parent links, declared coverage, family assignments, pair ownership and identifying fields passed. The independent generator tests recomputed planted findings and evidence including arithmetic. Rendering tests checked printed fields. All 1,328 views passed source, hash, geometry, mask, Page schema and label comparisons.

No exact file crossed splits or unrelated claim pairs. There were 212 distinct PDFs and 1,212 distinct JPEGs. Unchanged pages recur when a paired edit affects another document. Preserve both claim inventories. Group by parent and remove repeated identical page targets before any training export.

The audit compares all JPEG pairs using median-thresholded low-frequency DCT coefficients without the DC component. Hamming distance at most 12 flags a candidate. This heuristic detected the recompressed fixture. The nearest cross-split distance was 34. Visual inspection confirmed a Lotus lab report and a Saffron discharge summary with different text and layouts. No cross-split candidate was detected. Crops and perspective changes can evade the screen. Repeated forms can match despite different values. Within-split candidates are listed in ignored `data/generated/audit-dev/pairs.json` and have not all been adjudicated.

## Readability and readiness

Reviewed content regions from 20 local contact sheets under `data/generated/audit-dev/`. Each uses the last manifest example per family, type and page number with clean through severe columns. Also inspected single-page bill examples. Continuation headings and deliberate masks were visible. Shadows and folds cross identifiers and line items. Thumbnail review cannot certify every character.

Keep all flagged images out of scoring and training. Review original pixels against each target, clear any further unreadable values and recompute affected evidence before inclusion. Resolve duplicate candidates for the export, freeze the eligible manifest and complete the oracle checks, separate test lock and untouched parent validation baseline before requesting training approval. No physical captures, real-world accuracy, model inference or training were assessed.

## Source review

Codex reviewed the project cards and [existing research leads](PLAN.md#evaluation-data-research) on 18 December. Retain original synthetic development files locally with the Vera notice and dependency notices described in the cards. No external distribution rights assumed. Exclude ABDM examples from the image set because they are structured examples. Defer ClinOCR-Bench pending data-specific rights, provenance and overlap checks. Exclude MIMIC-IV-Note because its format and geography do not match. No external files were acquired or retained. No permissioned real records or independent phone captures were available in this run.
