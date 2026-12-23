# Day 11 · Browser OCR validation · 23 December 2026

**Keep Qwen3.5-0.8B as the frozen parent. Keep OCR as a fallback candidate for review.** The browser path found every planted fix, but it also flagged 6 of 22 clean claims. It fails the false-alarm guardrail. The [parent](parent-v1.md) failed schema validation throughout, so its absence of false alarms reflects abstention. Neither result qualifies an engine for release.

## Paired validation

The [clean-v1](clean-v1.md) validation split contains 42 claims. For both paths, native PDF routing agreed with gold types. The browser received only the supplied type, an opaque page ID and the matching JPEG. Each distinct image and type was processed once. Results were linked back to all occurrences. The Python scorer ran separately on routed and gold-type outputs. Results agreed.

| Measure | Browser OCR | Untouched parent |
|---|---:|---:|
| Contract-valid pages | 166 / 166 | 0 / 166 |
| Exact normalised fields | 1,656 / 1,832 (90.39%) | 0 / 1,832 |
| Matched fixes | 20 / 20 | 0 / 20 |
| Clean claims with false alarms | 6 / 22 (27.27%) | 0 / 22 |
| Unmatched fixes per claim inventory | 12 / 42 | 0 / 42 |
| Wrong evidence links | 0 | 0 |
| Verification prompts | 25 | 42 |

The [paired analysis](../ml/ocr_report.py) follows the [frozen protocol](baseline.md). Browser minus parent, in proportions, with family bootstrap intervals from 10,000 draws and seed 314159.

| Metric | Difference | Lower | Upper |
|---|---:|---:|---:|
| Field accuracy | 0.9039301310043668 | 0.8482532751091703 | 0.9596069868995634 |
| Recall | 1.0 | 1.0 | 1.0 |
| False alarm rate | 0.2727272727272727 | 0.09090909090909091 | 0.45454545454545453 |

Only Indigo and Saffron were sampled. These intervals capture limited layout variation. Real claims, camera views and image-only routing remain untested.

## Failure review

| Field group | Browser hits / eligible |
|---|---:|
| Indigo / Saffron | 777 / 916 and 879 / 916 |
| Bill / prescription | 872 / 978 and 327 / 336 |
| Discharge summary / report | 240 / 252 and 217 / 266 |
| Patient name / encounter ID | 146 / 166 and 143 / 166 |
| Invoice date / service start / service end | 44 / 44 each |
| Admission / discharge / prescription date | 42 / 42 each |
| Collection / reporting date | 38 / 38 each |
| Bill total / report ID | 40 / 40 and 16 / 38 |

No invalid outputs, page abstentions, timeouts, continuation errors, extra rows or populated absent or uncertain fields were recorded. Field-level uncertainty remains possible on valid pages.

Four Indigo clean claims had false subtotal findings with missing extracted rows. Another Indigo claim had a false identity finding. One Saffron claim had a false missing-report finding. The harness assumes complete invoice lines based on the fixture even when OCR drops rows. Before live use, evaluate row completeness and uncertain identifier handling on train fixtures. Request verification when evidence is incomplete. Preserve these frozen scores.

## Runtime and reference

Headless Chrome 159 used the [local Tesseract.js assets](probe.md) and English single-block recognition. Training transcripts scored 1,307 / 1,832 fields on original pixels and 1,782 / 1,832 after narrow-rule removal using the same parser. Only the filtered configuration ran on validation. No prompt changes or model updates.

Worker setup took 275.5 ms. Across 108 distinct requests, median page time was 0.41720000000298024 seconds and p95 was 0.6931000000014901 seconds. Timing includes loopback image fetch, hash, filtering, OCR and parsing. It excludes native routing, claim checks and result display. Parent timing was batched. No end-to-end latency comparison is established.

The [Qwen3.5-4B publisher files](https://huggingface.co/Qwen/Qwen3.5-4B/tree/main) list Apache-2.0 and approximately 9.32 GB of weight shards. The local GTX 1650 has 4.294967296 GB of device memory. The original weights alone exceed it. No checkpoint was found in the checked project and Hugging Face paths. CPU or offload feasibility remains unmeasured. No download, substitute or reference inference. The larger-model comparison is inconclusive.

## Reproduction

Use the project Python environment, Node, installed Chrome and the probe lockfile dependencies. To verify the existing run without new OCR, run

```sh
python -m ml.replay
python -m ml.ocr_review
python -m ml.reference_check
python -m unittest discover -s tests -v
node --test app/probe/*.test.mjs
```

The [runner](../ml/browser.py) uses a temporary profile and a loopback server. In a fresh approved workspace use `python -m ml.browser train`, then `python -m ml.browser practice` for the filtered training run. Use `python -m ml.browser validate` once after freezing the configuration. It refuses an existing output directory. Use `python -m ml.browser replay` for a local replay of a newly generated report. The review command pins this particular report, including timings. Preserve original source line endings for byte checks.

Ignored `runs/ocr-v1/` holds configuration, browser metadata, raw transcripts, strict outputs, errors, claim joins and scores. Settings SHA-256 `08f4cbc0deea3a9794228d7cf72aae99c9c83cce6e935503e5e95cab27ad85a8`. Report SHA-256 `fa586768ee6c0776bb5ba27c48d01a3a6bf2ab3d81100db40abbd2fde7852fcd`. Both the OCR and original parent reports replayed byte for byte. The holdout was never opened.
