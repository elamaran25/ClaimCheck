# Desktop browser feasibility · D3-local · 14 December 2026

**Pass for synthetic text only.** The Windows in-app browser reported Chrome/159.0.0.0 and 16 GiB device memory. The [server](../app/probe/server.mjs) reported AMD Ryzen 5 5600H and 16487870464 bytes system RAM. Peak browser memory was not measured.

| Stage | Observed output | Elapsed ms |
|---|---|---:|
| Navigation through module import | Local assets | 214 |
| Native PDF extraction and canvas render | Invoice 695974, PDF 589 bytes | 134 |
| English OCR worker setup | Local WASM and language data | 305 |
| Rendered page OCR | Invoice 695974 | 390 |
| Tilted, shaded JPEG OCR | Receipt 170912, JPEG 20094 bytes | 167 |
| Navigation to final check including fixture generation | PASS | 1261 |

The [browser script](../app/probe/run.mjs) checks exact fresh text after whitespace cleanup. PDF raster OCR sees only pixels. JPEG generation uses independent random digits. This is a transient smoke fixture outside all dataset splits. A sandboxed server initially timed out before navigation. Restarting on host loopback resolved it. No OCR service or patient input.

Start conservatively with a proposed 1 MiB per file, 1200 × 1600 pixels per decoded page or equivalent area, five pages per folder processed sequentially and a 60 second hard stop. The pixel budget matches the canvas. The file cap allows headroom over these sparse inputs and the folder and timeout limits follow the approved timing case. Validate and enforce limits before accepting uploads. Large files, dense tables, image-only PDF containers, physical photos, mobile, peak memory, network privacy, five-page p95 and VLM inference remain unverified.

## Reproduce

From the repository root with Node 24 and approved downloads, run `npm --prefix app/probe ci --ignore-scripts --omit=optional`, then `npm --prefix app/probe test` and `npm --prefix app/probe start`. Open http://127.0.0.1:4173/ and inspect the final status. Reload for new values. Stop the server with Ctrl+C.

[Lockfile](../app/probe/package-lock.json) metadata lists PDF.js 6.5.438, Tesseract.js and core 7.0.0 as Apache-2.0 and the English package 1.0.0 as MIT. Use the [4.0.0_best_int data](https://github.com/naptha/tessdata) locally under the upstream Apache-2.0 terms. Verify exact provenance and notices again before redistribution. The PDF references a standard font by name with local substitution. Canvas uses installed Arial for bitmap output under [Windows font guidance](https://learn.microsoft.com/en-us/typography/fonts/font-faq). No font, model binary or fixture is committed.
