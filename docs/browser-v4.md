# Day 14 · Browser fallback · 26 December 2026

**Clean browser parity passed.** The [planned](day14-plan.md) local prototype reproduced [Day 13](rows-v3.md), including the recovered subtotal and its page evidence. Advance to mixed-file integration tests. Gate C and deployment remain open.

| clean-v1 validation | Archived replay | Fresh OCR, fixed route | Fresh OCR, live route |
|---|---:|---:|---:|
| Exact fields | 1,674/1,832 | 1,674/1,832 | 1,674/1,832 |
| Valid pages | 166/166 | 166/166 | 166/166 |
| Planted fixes with exact evidence | 20/20 | 20/20 | 20/20 |
| Clean claims with false fixes | 0/22 | 0/22 | 0/22 |
| Unmatched fixes / wrong links | 0 / 0 | 0 / 0 | 0 / 0 |
| Verification prompts | 18 | 18 | 18 |
| Incomplete amount sequences reviewed | 8/8 | 8/8 | 8/8 |

All three paths retained the same page fields, ordered items, row counts or abstentions and finding signatures as the reference. There were no unsupported subtotal fixes or disagreements with Python findings. Paired differences for field accuracy, recall and false alarm rate were zero with family-resampled intervals [0, 0] on each path. These results establish agreement on reused development data. They cannot establish generalisation to unseen templates.

| Family, all paths | Fields | Exact fixes | Clean false alarms | Prompts | Row reviews |
|---|---:|---:|---:|---:|---:|
| Indigo | 795/916 | 10/10 | 0/11 | 15 | 8 |
| Saffron | 879/916 | 10/10 | 0/11 | 3 | 0 |

## Diagnostic performance

Windows, Headless Chrome 159, 108 unique clean JPEGs, 42 claims. Local worker startup took 256.6 ms. The combined run took 62,691.1 ms including reference transfers and browser exports. Claim checks across all paths and live link exercises took 28.7 ms. The probe clicked 268 source buttons and observed zero external page resource entries. Grayscale values differed on 34 validation images without changing row decisions. No validation page failed or timed out.

| Per unique page in ms | Median | p95 |
|---|---:|---:|
| Local fetch, hash, decode and preparation | 63.7 | 115.5 |
| Recognition | 436.9 | 783.7 |
| Live routing, parsing and row checks | 0.2 | 9.3 |
| Combined page work including comparison paths | 516.7 | 906.1 |

The end-of-run JavaScript heap observation was 21,603,247 bytes. Peak browser and worker memory remain unknown. The [formal cold and warm timing gate](baseline.md) requires mixed five-page folders. Single JPEG timings do not satisfy it.

## What ran

The [loopback probe](../ml/review_host.py) serves a fixed inventory of synthetic JPEGs and local worker assets. The [review screen](../app/probe/review.mjs) checks image hashes, reads text and TSV in one English Tesseract.js pass (PSM 6) and runs the unchanged Day 12 parser and Day 13 row detector. It uses the frozen cleaning function for OCR and the original canvas for ink. [Browser checks](../app/probe/claim.mjs) validate the v1 page schema, compare integer paise, dates, IDs and references, and link findings to source pages or inventory. They assume a confirmed encounter, complete manifest and additive invoice semantics.

- **Replay** uses archived OCR text, word positions and OpenCV grayscale for bills.
- **Fixed** uses fresh OCR and canvas pixels with the saved native heading route.
- **Live** uses the same fresh OCR and derives document type from opening lines alone. Conflicting or unsupported headings produce an unknown page.

The [evaluator](../ml/browser_review.py) scores the browser's exported findings against the ledger. Python independently checks the same predicted fields. Each claim retains its page IDs even when another claim shares its image. The first practice run exposed an incorrect join on shared images before scoring. The corrected practice run matched the Day 13 training reference across all paths, including the known report-ID error (19/20 fixes, one unmatched fix). Browser and OpenCV grayscale differed on 34 training bills without changing a row decision.

## Robustness and privacy

The smoke run exercised corrupt and oversized blobs, a forced deadline, a missing asset, literal markup rendering, cancellation during worker startup, reset, source image decoding, claim switching and reload. Automated review checks link targets programmatically. The interactive smoke test waits for one selected source image to decode. It does not inspect every rendered image visually. Node tests cover ambiguous headings, unsafe values, incomplete rows, independent totals, conflicting IDs and evidence links.

The first flagged training image per family and severity in the [camera manifest](photo-dev.md) provided six unscored bill fixtures. All completed and withheld row approval. Three had unmatched text lines and three had unmatched ink bands. These observations cannot establish accuracy or safety on photos. The camera labels still require independent review.

The app uses a loopback allowlist, same-origin resource policy, no-store responses and local worker assets. Automated Chrome uses a temporary profile and blocks non-loopback DNS resolution. The resource check covers page-visible performance entries only. Worker and system network traffic were not independently packet-captured. Raw exports stay in ignored local directories. The manual view is restricted to training fixtures. There is no upload endpoint for real documents.

## Reproduction

From the repository root with the existing project environment, local assets and earlier runs, start the training-fixture viewer with `python -m ml.browser_review serve`. Open the printed loopback URL, select a claim and choose **Review**. Use the linked buttons to inspect sources. Stop with Ctrl+C.

```sh
python -m unittest discover -s tests -v
node --test app/probe/*.test.mjs
python -m ml.browser_review smoke
python -m ml.replay
python -m ml.ocr_review
python -m ml.fallback_review
python -m ml.rows replay
python -m ml.browser_review replay
```

In a fresh approved workspace, use `python -m ml.browser_review practice` before `python -m ml.browser_review validate`. These refuse existing output directories. Replay checks the frozen settings and exported file hashes and recomputes the report without OCR. Preserve tool versions and source line endings. Timings vary across fresh runs.

Validation report SHA-256 `69ab22d6c0522aa5a77a9dc7132296455f8ea12198ca19bd335945440338b270`. Implementation `e11902c`. No holdout access, training, cloud or paid services.
