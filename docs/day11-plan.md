# Day 11 · Local comparison plan · 23 December 2026

**Decision to support** — Can browser OCR provide usable contract-valid extractions on the same synthetic pages where the untouched parent failed? Keep Qwen3.5-0.8B as the recorded parent. Treat OCR as a separate fallback candidate. Execution was separately approved. See [results](browser-v1.md).

## Before scoring

- Preserve [parent-v1](parent-v1.md), its prompt, raw predictions, scores and [frozen protocol](baseline.md). Replay offline and verify recorded hashes before and after the comparison. Leave the encrypted holdout and its passphrase alone. Exclude all flagged camera views.
- Use [clean-v1](clean-v1.md). Develop and test only on train. Freeze the browser, worker, language data, preprocessing, parser, routing, scorer revisions and failure handling before validation. Use a fresh ignored run directory. Refuse overwrite.
- Reuse the local Tesseract.js worker after verifying installed assets and disabling network fallbacks. Replace the [probe](probe.md) parser's layout assumptions with deterministic label and row parsing. Preserve raw text, leading zeros, printed order, dates and money units. Mark uncertain reads for verification. No inferred totals or corrections.
- Test the parser on train examples covering continuations, missing reports, unreadable totals, contradictory values, row order, decimal punctuation and ambiguous headings. Test timeout, malformed output and missing-page accounting. Verify the browser receives image bytes and supplied type only, with opaque join IDs. Keep labels, family, expected findings and template coordinates outside the browser.

## Comparison after approval

1. Confirm the validation manifest and image hashes. Score all 166 page occurrences across 42 claims. Reuse identical requests only with explicit source links. Preserve paired claims and report cache use separately from timing.
2. Use the same native PDF routes as the parent for the primary routed comparison and report gold-type scoring separately. An OCR-only router would be an additional experiment. Do not compare its results as though routing were identical.
3. Save raw OCR, strict extraction JSON, errors, page timings and claim findings locally. Score once with the existing harness. Show eligible fields and hits by family, type and critical field, invalid and abstained pages, extra rows, recall, false alarms, wrong links and verification prompts. Report paired differences with family-level uncertainty per protocol. Batch timings from the parent cannot establish relative interactive speed.
4. Record Qwen3.5-4B as unavailable unless its original checkpoint, licence, local capacity and separate run approval are confirmed. No substitute quantisation, downloads or cloud run in this plan. Missing reference evidence makes the larger-model comparison inconclusive.
5. Keep a revised schema prompt outside this comparison. A future prompt experiment requires its own dated decision, train-only design and fresh parent run. Keep the original scores visible.

**Day 11 is done when** the browser validation report replays from saved outputs, failure cases and denominators are checked, the larger reference has a result or documented absence, the parent choice is recorded and baseline integrity is reconfirmed. Passing this milestone does not authorise training or release.
