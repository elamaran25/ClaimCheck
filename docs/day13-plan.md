# Day 13 · Invoice row detection

Planned on 25 December 2026. Approved and [evaluated](rows-v3.md) on 26 December.

## Decision to make

Can we safely compare the sum of item amounts with the printed subtotal on more complete invoices? [Day 11](browser-v1.md) found all planted fixes but raised false alarms on clean claims. [Day 12](fallback-v2.md) removed those alarms and missed a genuine subtotal discrepancy. Its fixed page coordinates triggered review on every Indigo claim. Only 8 of 21 had fewer parsed rows than expected. Equal counts alone cannot establish completeness.

## Proposed change

Keep the archived OCR text, Day 12 field parser, identifier handling, routing, evidence links and scorer fixed. Replace only the evidence used to decide whether the line-item sum is safe to check. Implement a separate browser-compatible module and local replay entry point. Never use family IDs, template coordinates, expected row counts, gold values or agreement with the subtotal to choose a layout.

1. Check on training pages whether the same offline browser worker can supply word boxes. Archived text alone lacks positions. If needed, collect geometry separately with the same local assets and settings. Join by verified page ID and image digest. Require unambiguous alignment with archived item tokens. Never overwrite transcripts or substitute fresh readings. If alignment is unreliable in practice, stop before validation and document why.
2. Locate the item header and summary labels from printed words. Infer column spans from header positions and repeated numeric alignments. Estimate line spacing from the page's text height. Exclude grid rules and repeated headers. Require clear boundaries for each table or continuation. Keep summary amounts and footers outside the item region.
3. Independently scan image ink within the table for occupied lines, including lines dropped by OCR. Group wrapped descriptions only when their attachment is unique. Match printed rows in order to parsed descriptions and amount tokens on the same page. Preserve repeated items as separate rows. Require a unique match in both directions with no unexplained item lines. Record page, row bounds, matching tokens and reason for each abstention locally.
4. Permit the existing integer-paise subtotal check only when all contributing pages pass and required amounts are readable. Otherwise request “please verify” for the uncertain evidence. Preserve independent printed-total checks. Never fill missing amounts by subtraction.

## Practice and freeze

Use only clean-v1 training pages and synthetic training fixtures during development. Keep labels in the test harness. Pair each complete invoice with damaged variants and assert both the row mapping and the resulting claim decision.

| Fixture | Required behaviour |
|---|---|
| Shifted margins, scaling, changed column order, different spacing, ruled and unruled tables | Identify complete rows across layouts. A balanced invoice stays clean and a planted subtotal mismatch produces the exact linked fix. |
| Repeated prices, identical adjacent items, wrapped names, repeated headers and page breaks | Preserve every distinct printed row once. Ambiguous attachment or missing continuation requires review. |
| OCR omits a line, duplicates another to keep the count equal, merges rows or drops an amount | Withhold the subtotal fix even if apparent counts or sums agree. |
| Cropped table, missing anchors, conflicting boxes, totals only, unrelated numeric footer | Reject unsupported row matches. A separately planted printed-total error remains detectable. |

Run Node and Python suites, including missing geometry, incorrect page joins, unchanged non-row decisions and refusal to overwrite outputs. Replay the parent, Day 11 and Day 12 reviews. Pin code, inputs, dependencies and settings before scoring. Write only to fresh ignored candidate paths. Keep the holdout sealed. No training, downloads, cloud or paid services.

## Done condition and adoption decision

After practice passes, run one frozen paired clean-v1 validation comparison against both prior OCR versions. Score before inspecting individual validation errors. Save a separate aggregate report with per-family denominators, paired intervals under the [existing protocol](baseline.md), row-review reasons, complete versus incomplete rows and changed claim decisions. Verify prior report hashes again. Record failures without retuning on validation.

Recommend further integration only if all of these hold on the same validation inventory.

- Recover the specific missed subtotal with exact evidence and retain all other planted fixes (20/20).
- Keep clean claims with false fixes at 0/22, unmatched fixes and wrong links at zero. No incomplete invoice may gain an unsupported subtotal fix.
- Preserve Day 12 field results by family, contract validity and unrelated decisions. Reduce unnecessary reviews on complete invoices and total verification prompts below Day 12's 31.
- Pass practice regressions and reproduce all prior reports unchanged.

A failed criterion keeps the candidate experimental. A successful comparison still uses previously seen validation families and does not establish performance on unseen templates. Retain the [baseline selection rules](baseline.md). No automatic deployment.
