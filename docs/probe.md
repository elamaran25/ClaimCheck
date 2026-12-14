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

## D3-scans · fixture manifest and limitations

Start the same local server and open http://127.0.0.1:4173/hospital. Run again repeats a fixed fictional pair. Use Preview to inspect the filtered scan or original, Enlarge to check digits and Raw OCR to diagnose parsing errors.

| Development fixture | Noise seed | Clean PNG | Noisy JPEG | Filtered JPEG input converted to PNG |
|---|---|---|---|---|
| Inpatient bill | 314159 | 35/35 | 1/35 | 29/35 |
| Payment receipt | 314160 | 10/10 | 0/10 | 4/10 |
| Combined | Same pair | 45/45 | 1/45 | 33/45 |

Original English [fictional values and labels](../app/probe/sample.mjs), installed Arial as above, browser-generated in memory only. [Renderer](../app/probe/hospital.mjs) applies rotation, blur, uneven illumination, fold shading, speckle and compression together. Filtering uses local brightness thresholds on the decoded JPEG. No ground truth enters filtering or OCR. Browser rasterisation can vary.

Tesseract.js English, single-block mode, full page. Count exact string matches after whitespace cleanup for each designated label and numbered row cell. Missing or ambiguous lines lose credit. Headers, stamps and footers unscored. This layout-specific parser also contributes errors. The filtered bill rate 2445.00 became 244500 despite correct totals. Verify uncertain fields against the original.

Development demonstration only. Exclude this family from evaluation. Filtering was tried after inspecting noisy results. No held-out evidence, physical capture, mobile validation or change to the frozen scoring protocol.

## D3-vision · local comparison procedure

Use the same synthetic scans as D3-scans. With the approved [Qwen3.5-0.8B vision model](https://ollama.com/library/qwen3.5:0.8b) installed in Ollama, verify the local digest with `ollama list` and vision capability with `ollama show qwen3.5:0.8b`. The [publisher card](https://huggingface.co/Qwen/Qwen3.5-0.8B) and Ollama listing identify Apache-2.0. No weights are distributed here.

Start the local server as above. On /hospital wait for Tesseract to finish, then select **Run Qwen3.5-0.8B**. Switch documents and expand **Raw text comparison** for unparsed readings, local request time and image hash. Run again clears the in-memory comparison. Use fictional samples only.

The browser sends each original noisy JPEG sequentially to the loopback server, which checks the request origin and forwards the image with a fixed [plain text prompt and options](../app/probe/vision.mjs) to local Ollama. Compare SHA-256 of the request bytes with the browser source before scoring. The model gets no OCR, field answers, template positions or filtered scan. Inference engines can resize internally. Use the same [label and row parser](../app/probe/sample.mjs) on both outputs. No attempts to repair format or correct numbers. Missing and ambiguous fields lose credit. Failed requests are incomplete.

This exploratory transcription check is separate from the v1 schema baseline. It does not test in-browser VLM execution, structured JSON, template generalisation or production latency.

### Observed 14 December 2026

Ollama 0.40.21, Q8_0 model ID `de63045f2975`, Windows laptop with GTX 1650. Server request times include local inference and first-use setup for the bill. Different document lengths and startup make these unsuitable for a warm versus cold estimate.

| Synthetic page | Noisy OCR | Noisy Qwen | Filtered OCR | Qwen request | JPEG SHA-256 |
|---|---|---|---|---|---|
| Bill | 1/35 | 35/35 | 29/35 | 136077 ms | `fb51052b65c0ee632a8278d21e7da8c50772bdbaf9afda2e2c32b106a68507e1` |
| Receipt | 0/10 | 9/10 | 4/10 | 4871 ms | `1e7c3120d6907a8a9b0de45b46be19d8f4e3222659bf07516f79214a831b74c5` |
| Combined | 1/45 | 44/45 | 33/45 | | |

Qwen preserved the laboratory rate decimal and both payment totals. Its receipt surname was Niveelle instead of Nivelle. This could generate a false identity warning, so verify against the source. The bill request alone exceeded the cold folder budget. Keep model selection open.
