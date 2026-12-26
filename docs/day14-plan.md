# Day 14 · Browser integration and robustness

Planned, approved and [evaluated](browser-v4.md) on 26 December 2026.

**Decision** — Can the local browser reproduce [Day 13](rows-v3.md) and safely defer when OCR evidence is incomplete? A pass advances the fallback to wider integration testing. The [selection and timing protocol](baseline.md) remains in force.

## Scope and boundaries

Build an isolated loopback browser probe for synthetic fixtures. Keep the parent and Day 11–13 sources, settings and outputs unchanged. Use the existing local Chrome, English worker and locked assets. No model or dependency downloads, training, external endpoints, paid services, real uploads or holdout access. Use a new ignored output directory that refuses overwrite.

Exercise browser decoding, OCR, routing, parsing, row verification and linked findings. Provide a minimal review view with page navigation, inventory links, verification reasons, cancel and reset. Keep general file intake and production UI for later milestones.

## Integration sequence

1. Replay and hash the prior reports. Build a manifest restricted to [clean-v1](clean-v1.md) development records. Verify page ID, digest, file order and pagination. Keep labels and expected findings outside the browser. Develop on Lotus and Cedar only.
2. Reuse [fallback](../app/probe/fallback.mjs) and [row inspection](../app/probe/rows.mjs) unchanged. Request text and word positions in the same worker pass. Retain original image pixels for row checks and a separate rule-cleaned canvas for OCR. Compare canvas grayscale with Day 13's OpenCV decoding on practice pages. Log differences that affect decisions.
3. Implement browser equivalents of pagination, schema checks and the applicable [claim rules](../ml/checks.py) and [OCR safeguards](../ml/fallback.py). Compare against the frozen Python reference outside the browser. Require exact integer paise, field states, page paths and inventory links. Render OCR as plain text. Never infer a missing amount from totals or allow uncertain rows to trigger subtotal fixes.
4. Test three paths separately. Replay archived text and boxes with reference pixels to isolate browser logic. Then run fresh OCR with the frozen native heading route to isolate recognition and decoding. Finally derive routing from page content alone and report unknown or conflicting headings separately. Never silently substitute the reference route in the live path.
5. Freeze code, assets, environment, input hashes, fixture order and thresholds after practice. Run one paired clean validation comparison per path on Indigo and Saffron. Preserve all claims and failures in the denominator. Match each finding by claim, rule, target, exact links and inventory. Report per-family and pooled results, paired intervals, changed decisions and stage-specific failures. Diagnose after scoring and retain failed runs without validation tuning.

## Robustness checks

| Practice case | Expected behaviour |
|---|---|
| Balanced bill and planted subtotal mismatch, repeated prices, shifted columns, grid lines and continuations | Preserve the exact linked fix on complete evidence. Clean controls stay clean. |
| Missing or duplicated lines, missing page, unreadable amount, cropped summary, conflicting boxes or pagination | Show “please verify” for uncertain evidence. Withhold dependent fixes and preserve independently supported checks. |
| Conflicting headings, ambiguous IDs, unsupported page or uncertain report reference | Show the source of uncertainty. Never invent an identity or assert a missing paper from incomplete inventory. |
| Corrupt image, oversized input, missing worker asset, timeout, cancellation or late response | Stop safely, identify affected pages, release resources and prevent partial results from appearing complete. |
| Repeat, reset, switch claim, offline reload and OCR text containing markup | No stale evidence, executable OCR text, persisted document content or off-loopback requests. Inspect worker and browser network activity. Click through page and inventory links. |

Use controlled training fixtures for assertions. Exercise a fixed manifest sample of mild, moderate and severe [simulated camera views](photo-dev.md) from training families only. Record completion, abstention reasons, latency and examples for review. The [audit](audit-dev.md) leaves these views flagged. Exclude them from accuracy, recall and false-alarm scoring until readability, labels and expected findings are independently reviewed and frozen. Do not treat clean parent labels as camera truth.

## Done condition

- Replay must match Day 13 page states, ordered items, verification decisions and evidence exactly. Investigate any disagreement even when aggregate scores match.
- For each fresh clean path require all 20/20 exact fixes including the recovered subtotal, 0/22 false alarms, zero unmatched fixes or wrong links, no unsupported subtotal and no more than 18 prompts. Retain 166/166 valid pages, at least 1,674/1,832 exact fields and no family or critical-field regression. Keep the eight incomplete amount sequences under review wherever still incomplete.
- Pass browser safety and failure fixtures, Python and Node suites, and unchanged replay of earlier reports. Record failures and block advancement if any acceptance check fails.
- Report cold worker startup, decode, recognition, checks, end-to-end elapsed time, failures and available memory observations. Label JPEG probe timings diagnostic. The formal timing gate requires the frozen mixed five-page folders, at least 20 per condition, cold p95 at most 60 seconds, warm p95 at most 30 seconds and no timeouts. Leave it open until that workload is measured.
- Publish only reviewed code, synthetic tests and aggregate documentation after approval. Record implementation hashes, results and limitations in the project trackers. Keep raw images, OCR, boxes and per-claim logs local. No deployment or Gate C decision.
