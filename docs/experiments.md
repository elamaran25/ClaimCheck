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
| D3-scans | Fixed synthetic development pair outside splits | English 4.0.0_best_int via @tesseract.js-data/eng 1.0.0 | Desktop browser PSM 6, seeded noise and local threshold | Unmetered | [Clean 45/45, noisy 1/45, filtered 33/45](probe.md) | 54a597d |
| D3-vision | D3-scans development pair | Ollama qwen3.5:0.8b Q8_0 de63045f2975 | GTX 1650, temperature 0, seed 314159, thinking off, 4096 context, 1024 output cap | Unmetered | [Noisy Qwen 44/45, noisy OCR 1/45, filtered OCR 33/45](probe.md) | 8aee717 |

## 2026-12-15 · Generate

| Run ID | Data version and split | Base model | Settings | GPU hours | Metrics and report | Commit |
|---|---|---|---|---|---|---|
| D45-rebuild | truth-dev-v1 train and validation | None | Python CPU, seed 20261215, default repeats | No GPU run | 84 claims, 9 tests passed, [manifest](truth-dev.md) and claim bytes reproduced. No accuracy measurement. | 5295ca9 |

## 2026-12-16 · Generate

| Run ID | Data version and split | Base model | Settings | GPU hours | Metrics and report | Commit |
|---|---|---|---|---|---|---|
| D6-print | print-dev-v1 train and validation | None | CPU, seed 20261215, default repeats, ReportLab 5.1.3 | No GPU run | 328 PDFs, 332 pages, 12 tests passed. [Rebuild](print-dev.md) matched existing bytes. No accuracy measurement. | f824713 |

## 2026-12-17 · Generate

| Run ID | Data version and split | Base model | Settings | GPU hours | Metrics and report | Commit |
|---|---|---|---|---|---|---|
| D7-photo | photo-dev-v1 train and validation | None | CPU, seed 20261215, default repeats, paper-crease recipe | No GPU run | 332 source pages, 1,328 verified images. 16 tests passed. [Rebuild](photo-dev.md) matched existing bytes. No accuracy measurement. | 3cbb454 |

## 2026-12-18 · Generate · Day 8

| Run ID | Data version and split | Base model | Settings | GPU hours | Metrics and report | Commit |
|---|---|---|---|---|---|---|
| D8-audit | truth, print and photo-dev-v1 train and validation | None | CPU, seed 20261215, default repeats, DCT distance limit 12 | No GPU run | [Audit](audit-dev.md) verified 332 pages and 1,328 views. Closest cross-split distance 34. All 20 tests passed. | e2e7f0b |

## 2026-12-20 · Evaluate · Day 9

| Run ID | Data version and split | Base model | Settings | GPU hours | Metrics and report | Commit |
|---|---|---|---|---|---|---|
| D9-oracle | truth-dev-v1 and print-dev-v1 train and validation | None | CPU, seed 20261215, default repeats, native PDF text and gold JSON | No GPU run | [Per split](evaluation-dev.md) 166/166 routes, 1,832/1,832 gold fields, 20/20 fixes, 0/22 clean false alarms. No model scores. | edad2a7 |

## 2026-12-21 · Evaluate · Day 10

| Run ID | Data version and split | Base model | Settings | GPU hours | Metrics and report | Commit |
|---|---|---|---|---|---|---|
| D10-parent | clean-v1 validation | Qwen3.5-0.8B 2fc0636 | Local GTX 1650, FP16, greedy, seed 20261215, native and gold routes | 0.2940109548888889 batch wall hours on GPU, excluding load | [Report](parent-v1.md) 0/1,832 fields, 0/20 fixes, 0/22 false alarms, 166/166 invalid | 038cee2, 78274be |

## 2026-12-23 · Evaluate · Day 10 follow-up

| Run ID | Data version and split | Base model | Settings | GPU hours | Metrics and report | Commit |
|---|---|---|---|---|---|---|
| D10-diagnose | clean-v1 validation and holdout-v1 custody | Saved Qwen3.5-0.8B outputs | CPU replay, original settings, offline seal | No GPU run | [Diagnostics](holdout-v1.md) 97 plain patient names and 11 header-only outputs among 108. Receipt verified. No test scores. | 92e9fb6 |

## 2026-12-23 · Evaluate · Day 11 planning

No run. Day 11 comparison planned against clean-v1 and the archived parent. No new measurements or GPU use.

## 2026-12-23 · Evaluate · Day 11 execution

| Run ID | Data version and split | Base model | Settings | GPU hours | Metrics and report | Commit |
|---|---|---|---|---|---|---|
| D11-ocr | clean-v1 train and validation | Tesseract.js English vs saved Qwen3.5-0.8B | Local Chrome, narrow-rule removal, PSM 6, native and gold routing | No model GPU run | [Replay](browser-v1.md) 90.39% field accuracy, 20/20 fixes and 27.27% false alarms. 4B unavailable. | 16c9ad4 |

## 2026-12-23 · Train · Day 12 planning only

No pilot run. Header-based estimate only for the untouched Qwen3.5-0.8B checkpoint. No GPU training hours, measured peaks or step timings. See [memory assumptions](day12-plan.md).

## 2026-12-25 · Day 12 · Offline preflight

| Run ID | Data version and split | Base model | Settings | GPU hours | Metrics and report | Commit |
|---|---|---|---|---|---|---|
| D12-preflight | clean-v1 train only | Qwen3.5-0.8B config and processor | CPU, meta tensors, frozen prompts and image size | No GPU run | 852,985,920 unique parameters. 108 distinct images. Longest answer including EOS 578 tokens. [Planning results](day12-plan.md) | Local at af0832a |

## 2026-12-25 · Evaluate · Day 12 OCR fallback

| Run ID | Data version and split | Base model | Settings | GPU hours | Metrics and report | Commit |
|---|---|---|---|---|---|---|
| D12-ocr | clean-v1 train and validation | Archived Tesseract.js English | Node reparse, pixel row count, verification rules, paired replay | No GPU run | [Report](fallback-v2.md) 1,674/1,832 fields, 19/20 fixes, 0/22 false alarms. 31 verification prompts. | 1fd5f35 |

## 2026-12-25 · Evaluate · Day 13 planning

[Day 13 plan](day13-plan.md) only. No run ID, GPU use or new metrics. D12-ocr remains unchanged.

## 2026-12-26 · Evaluate · Day 13 invoice rows

| Run ID | Data version and split | Base model | Settings | GPU hours | Metrics and report | Commit |
|---|---|---|---|---|---|---|
| D13-rows | clean-v1 train and validation | Tesseract.js English | Offline Chrome PSM 6 word boxes, archived text, ink bands, paired replay | No GPU run | [Report](rows-v3.md) 1,674/1,832 fields, 20/20 fixes, 0/22 false alarms, 18 prompts. | 15ea9db |

## 2026-12-26 · Evaluate · Day 14 planning

[Day 14 plan](day14-plan.md) only. No new run, GPU work or measurements. D13-rows remains the reference.

## 2026-12-26 · Evaluate · Day 14 browser fallback

| Run ID | Data version and split | Base model | Settings | GPU hours | Metrics and report | Commit |
|---|---|---|---|---|---|---|
| D14-browser | clean-v1 train and validation, photo-dev-v1 train stress only | Tesseract.js English | Headless Chrome 159, PSM 6, archived replay and shared fresh recognition with fixed and live routes | No model GPU run | [Report](browser-v4.md) 1,674/1,832 fields, 20/20 fixes, 0/22 false alarms, 18 prompts. Camera samples excluded from scoring. | e11902c |
