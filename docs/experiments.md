# Experiment log

2026-12-12 · Understand — Planning only. No runs, GPU usage measurements or metrics to report. Browser feasibility, OCR comparison and physical recapture evaluation are planned only. No consented records available. Add the untouched baseline before any training pilot. Link each run to its repository scorer output.

| Run ID | Data version and split | Base model and revision | Settings and hardware | GPU hours | Metrics and report | Commit |
|---|---|---|---|---|---|---|

2026-12-12 · Design — Contract unit tests only. No dataset, training, inference, GPU run or benchmark metrics. See [evidence](evidence.md).

## 2026-12-14 · Design

| Run ID | Data version and split | Base model and revision | Settings and hardware | GPU hours | Metrics and report | Commit |
|---|---|---|---|---|---|---|
| D3-local | Ephemeral synthetic fixtures outside splits | English 4.0.0_best_int via @tesseract.js-data/eng 1.0.0 | PDF.js and Tesseract.js worker, Windows Ryzen 5 5600H | Unmetered, no training | [Exact text pass, 1261 ms total](probe.md) | bf568bc |
| D3-visual | Fresh synthetic probe fixtures outside splits | English 4.0.0_best_int via @tesseract.js-data/eng 1.0.0 | D3-local desktop, visible previews | Unmetered | Both visual comparisons passed, 1288 ms then 672 ms. No accuracy estimate | 3bc48e7 |
