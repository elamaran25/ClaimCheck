# Codex Evidence Pack

## 2026-12-12 · Understand · Planning draft

- **Task** — Read AGENTS.md, restate scope, research candidates and free infrastructure, design the dataset-first schedule and gates, and initialise tracking.
- **Chat ID** — `01a26a02-2018-72b0-a9c6-591c8d6832e6` from CODEX_THREAD_ID.
- **Model** — Astra 6.3, as reported by the entrant.
- **Reasoning effort** — Medium, confirmed by the entrant. Appropriate for synthesising known constraints and researching alternatives. This is a retrospective assessment of fit.
- **Capabilities used** — Local instruction and workspace inspection, public web documentation review, clarification request and Markdown edits.
- **Result** — [Plan](PLAN.md), [decision record](decisions.md) and [experiment log](experiments.md) drafted. Project stages defined in the revision below. Workflow subsequently approved. No code, installs, model downloads, training, publishing or scheduled jobs. No feature tests or benchmark results.
- **Commit** — Planning records first committed in `adff431`.

## 2026-12-12 · Understand · Planning revision

- **Task and chat** — Revise the schedule, live application gate and evaluation research in `01a26a02-2018-72b0-a9c6-591c8d6832e6`.
- **Model and effort** — Astra 6.3 Medium per entrant. A bounded planning revision with evidence checks and no implementation.
- **Evidence** — Entrant confirmed workshop date and lack of consented data. Challenge screenshots supplied the relative deadline and rubric. Reviewed public sources in [evaluation research](PLAN.md#evaluation-data-research) and [live acceptance](PLAN.md#live-application-acceptance).
- **Result** — Dated project stages and gates reviewed. Live fresh-file processing required. No real-world accuracy claims, browser runtime tests or deployments. Exact cutoff unverified.
- **Commit** — `adff431` after workflow approval.

## 2026-12-12 · Design · Git connection and v1 contracts

- **Chat** — `01a26a02-2018-72b0-a9c6-591c8d6832e6`.
- **Model and effort** — Astra 6.3 Medium per entrant for this chat. Medium fits a scoped contract implementation with executable acceptance checks. The planning table records proposed effort.
- **Task and done check** — Connect GitHub first. Verify matching branch hashes and exercise every page type, missing values, uncertainty, continuations, duplicate sources and generated schema consistency.
- **Result** — Remote initially had no heads. Verified the planning push [adff431](https://github.com/elamaran25/ClaimCheck/commit/adff431b01d83e433ab678b330e9fbe4e2acf997) and contract push [02f999d](https://github.com/elamaran25/ClaimCheck/commit/02f999d5f7e532305b6f86c9a738fdcba1917416) against main.
- **Verification** — Python unittest discovery passed all six [tests](../tests/test_contracts.py) after replacing unstable generic schema names with named types. Used the preinstalled runtime. Fresh installation, independent browser validation and model extraction remain untested.

## 2026-12-14 · Design · Day 3

- **Chat** — `01a27569-0198-7a00-84d4-60def4aeb755`. Thread metadata reports `gpt-6.3-astra`, medium effort. Scoped protocol decisions and executable feasibility checks suited medium effort.
- **Done condition** — Freeze baseline, rules, evidence and timing. Verify contracts and fresh synthetic PDF and photo text on the laptop. Record Gate A approval and verify GitHub.
- **Result** — Entrant approved local downloads and conditional sign-off. Gate A passed after Python unittest discovery, Node fixture and negative checks and [desktop verification](probe.md). Browser used a simulated photo. No physical capture, mobile check, trained model, accuracy benchmark or public deployment.
- **Implementation** — Reviewed and pushed [protocol 0e38e9e](https://github.com/elamaran25/ClaimCheck/commit/0e38e9e586342735f3778ba5d918f5bc3a10a2c3) and [probe bf568bc](https://github.com/elamaran25/ClaimCheck/commit/bf568bcbdda9cb5425cbbd62da98c70e5081c3e9). Verified origin/main at the probe commit before this evidence update.

## 2026-12-14 · Design · Day 3 visual review

- Chat `01a27569-0198-7a00-84d4-60def4aeb755`, `gpt-6.3-astra`, medium for a focused UI change and browser verification.
- Done when both generated previews can be compared against the readings after a rerun. Node probe tests passed. Visually verified both sets of numbers in the desktop browser and exercised the full-page checkbox. Mobile layout untested.
- Verified [3bc48e7](https://github.com/elamaran25/ClaimCheck/commit/3bc48e7b5caacf6f7251e5275229712ea2400a8d) on origin/main.

## 2026-12-14 · Design · Hospital scan stress test

- Chat `01a27569-0198-7a00-84d4-60def4aeb755`, `gpt-6.3-astra`, medium for scoped synthetic rendering and paired browser diagnostics.
- Done when the itemised bill and linked receipt are visible and exact matches measured on clean and noisy pages. Node probe tests passed, including reconciliation and decimal loss. Browser repeat verified [scores](probe.md) and enlarged view. Filtered readings still need review.
- Verified [54a597d](https://github.com/elamaran25/ClaimCheck/commit/54a597d98d8b2de002d183ace571ea5c458bd12d) on origin/main.

## 2026-12-14 · Design · Local VLM comparison

- Chat `01a27569-0198-7a00-84d4-60def4aeb755`, `gpt-6.3-astra`, medium for scoped integration, test design and browser verification.
- Done when both noisy JPEGs have verified matching input hashes, real model responses and side-by-side scores. Entrant approved local download and inference. Node probe tests passed. Checked raw transcripts, surname error and [timings](probe.md) in the UI.
- Verified [8aee717](https://github.com/elamaran25/ClaimCheck/commit/8aee71735d2a411cb0c01f47e31ae8a9357abdf4) on origin/main. No training, held-out evaluation or deployment.

## 2026-12-15 · Generate · Days 4–5

- Chat `01a27aa5-fd3b-7153-9f35-8a4f37eeb165`, `gpt-6.3-astra`, medium for a bounded generator with frozen rules and executable checks.
- Done when the same seed reproduces truth and each alteration has a unique expected finding with exact evidence.
- Verified [5295ca9](https://github.com/elamaran25/ClaimCheck/commit/5295ca91c9ccbb4e784844efc02900f5093a0141) on origin/main. All 9 tests passed with bundled Python and again after approved installation in the isolated environment. Regeneration matched the [manifest digest](truth-dev.md) and existing bytes for 84 claims.
- Checked the mutation ledger independently on development fixtures. No test data generated, rendering, production rule evaluation or training. Generated outputs remain local.

## 2026-12-16 · Generate · Day 6

- Chat `01a27fb1-7027-7020-8a21-83e563ed5cc9`, Astra 6.3, Medium (user confirmed) for bounded layout work and automated page checks.
- Done when development layouts reproduce printed values and page links, including continued bills and obscured totals, with recorded licences and visual inspection.
- Verified [f824713](https://github.com/elamaran25/ClaimCheck/commit/f824713547ee9917730145eacde05ce527630a31) on origin/main. All 12 tests passed after making the continuation heading assertion case-insensitive. Repeated default rendering matched all bytes. PDFium checked field regions and page identity across 332 pages. Reviewed Poppler previews of each family and document type, masks and continuation pages, including a browser comparison of invoices.
- [Data card](print-dev.md) records the local digest and limitations. PDFs stayed local. No physical printing, phone simulation, held-out generation, OCR evaluation or training.

## 2026-12-17 · Generate · Day 7

- Chat `01a27fb1-7027-7020-8a21-83e563ed5cc9`, Astra 6.3, Medium (user confirmed) for bounded image transforms, geometry and label checks.
- Done when reproducible camera variants retain source links and field coordinates, covered values become unreadable and local comparisons and tests are available.
- Verified [3cbb454](https://github.com/elamaran25/ClaimCheck/commit/3cbb4547fd7c5a8b1b97fc5511ca2b85d3857ccd) on origin/main. All 16 tests passed. Regeneration matched existing bytes. Saved-file checks passed for all 1,328 views. Inspected invoice samples across families and levels, corrected a crease extending onto the background and reviewed the rebuilt sheet.
- [Dataset card](photo-dev.md) covers review flags and limitations. No physical captures, exhaustive readability review, held-out generation, training or OCR evaluation. Generated assets stayed local.

## 2026-12-18 · Generate · Day 8

- Chat `01a28a32-bb72-7342-a469-3ba0c5370f5d`, gpt-6.3-astra, Medium (thread metadata) for cross-checking deterministic lineage, duplicate fixtures and visual samples.
- Done when planted leaks and duplicates fail checks, train and validation samples and rights are reviewed, and coverage and readiness are recorded.
- Verified [e2e7f0b](https://github.com/elamaran25/ClaimCheck/commit/e2e7f0b875bf74233edb5b7f01c10a72671a0612) on origin/main. All 20 tests passed. [Audit](audit-dev.md) found no cross-split matches under the documented checks. Readability review was sampled. Training remains on hold. No reserved content accessed.

## 2026-12-20 · Evaluate · Day 9

- Chat `01a28a32-bb72-7342-a469-3ba0c5370f5d`, gpt-6.3-astra, Medium (thread metadata) for deterministic rule design, ledger checks and scoring edge cases.
- Done when native headings route correctly, the oracle recovers all findings and exact evidence without extras, and invalid outputs and abstentions retain their denominators.
- Verified [edad2a7](https://github.com/elamaran25/ClaimCheck/commit/edad2a7d99d8374753d98dc4590968eb24bc49ec) on origin/main. All 31 tests passed. [Development results](evaluation-dev.md) show 20/20 fixes and 0/22 clean false alarms per split. No reserved content, model downloads, model inference or training.

## 2026-12-21 · Evaluate · Day 10

- Chat `01a28a32-bb72-7342-a469-3ba0c5370f5d`, gpt-6.3-astra, Medium (thread metadata) for data integrity, offline inference and strict replay.
- Done when eligible splits reproduce, the independent test seal is confirmed and untouched parent outputs, timings and scores are saved. Partial completion. Reserved family placeholders were excluded. Actual test custody remains unverified.
- Verified [038cee2](https://github.com/elamaran25/ClaimCheck/commit/038cee21e1218728804691c0ac5318e6d0559690) and [78274be](https://github.com/elamaran25/ClaimCheck/commit/78274bed1feb77b159482451ba43dcceaf36c309) on origin/main. Rebuild, audit, oracle and 36 tests passed. [Parent validation](parent-v1.md) replay matched the saved report. All 166 pages failed contract validation. No test access or training.

## 2026-12-23 · Evaluate · Day 10 follow-up

- Chat `01a28a32-bb72-7342-a469-3ba0c5370f5d`, gpt-6.3-astra, Medium (thread metadata) for offline custody, separation checks and read-only validation diagnostics.
- Done when the original report replays unchanged, failures are quantified and a user-controlled encrypted archive and receipt verify without displaying held-out content.
- Verified [92e9fb6](https://github.com/elamaran25/ClaimCheck/commit/92e9fb6d43801a3fcf6d9dca8f73778fac0a92ca) on origin/main. All 40 tests passed. [Seal and diagnostics](holdout-v1.md) complete. The baseline and development digests matched. No new inference, training or held-out scoring. External backup and final evaluation remain unverified.

## 2026-12-23 · Evaluate · Day 11 planning

- Chat `01a28a32-bb72-7342-a469-3ba0c5370f5d`, gpt-6.3-astra, Medium (thread metadata) for comparison design and scope review.
- Reviewed [Day 11 plan](day11-plan.md) against the frozen protocol at `467f82f`. Planning only. No run, holdout access or publication.

## 2026-12-23 · Evaluate · Day 11 execution

- Chat `01a28a32-bb72-7342-a469-3ba0c5370f5d`, gpt-6.3-astra, Medium (thread metadata) for browser integration, paired scoring and false alarm review.
- Done when the browser report replays, failures are reviewed, reference availability and parent choice are recorded and the original baseline remains intact.
- Verified [16c9ad4](https://github.com/elamaran25/ClaimCheck/commit/16c9ad4b2e0156bf5ae3f40cd69e7de6a0808747) on origin/main. Passed 44 Python and 10 Node tests. [Browser validation](browser-v1.md) replayed with 1,656/1,832 field hits and 6/22 clean false alarms. Parent replay unchanged. No 4B inference, training or holdout access.

## 2026-12-23 · Train · Day 12 planning only

- Chat `01a28a32-bb72-7342-a469-3ba0c5370f5d`, gpt-6.3-astra, Medium (thread metadata) for checkpoint accounting, resource limits and pilot design.
- [Planning assessment](day12-plan.md) against `af0832a`. Local full AdamW pilot on hold. Original settings and report hashes matched. No test access, updates or new commit.

## 2026-12-25 · Day 12 · Offline preflight

- Chat `01a28a32-bb72-7342-a469-3ba0c5370f5d`, gpt-6.3-astra, Medium (thread metadata) for architecture and training sequence preflight.
- [Results](day12-plan.md) at base `af0832a`. Meta parameter shapes matched. Compact targets round-tripped. Baseline settings and report digests matched. No held-out access or publication.

## 2026-12-25 · Evaluate · Day 12 OCR fallback

- Chat `01a28a32-bb72-7342-a469-3ba0c5370f5d`, gpt-6.3-astra, Medium (thread metadata) for conservative OCR checks, paired replay and regression analysis.
- Done when dropped rows and ambiguous IDs have tests, the new comparison replays separately and previous reports remain unchanged. Adoption requires fewer false alarms without lost recall.
- Verified [1fd5f35](https://github.com/elamaran25/ClaimCheck/commit/1fd5f35117eb4074479ac1a2927ea54328de4868) on origin/main. All 49 Python and 12 Node tests passed. [Comparison](fallback-v2.md) eliminated observed clean false alarms but missed a planted subtotal. Adoption deferred. Parent and Day 11 reports replayed unchanged. No holdout access or training.

## 2026-12-25 · Evaluate · Day 13 planning

- Chat `01a28a32-bb72-7342-a469-3ba0c5370f5d`, gpt-6.3-astra, Medium (thread metadata) for row evidence design and regression criteria.
- Done when the [plan](day13-plan.md) defines training-only practice, a frozen comparison and explicit recall and false-alarm checks.
- Plan written against `add0b52`. No implementation commit, experiment or holdout access.

## 2026-12-26 · Evaluate · Day 13 invoice rows

- Chat `01a28a32-bb72-7342-a469-3ba0c5370f5d`, gpt-6.3-astra, Medium (thread metadata) for detector design, regression analysis and paired evaluation.
- Done when the exact missed subtotal returns without false alarms, unsupported fixes or unrelated changes, and prior reports replay unchanged.
- Verified [15ea9db](https://github.com/elamaran25/ClaimCheck/commit/15ea9db5a26125d0fea84fd210b94956ae734090) on origin/main. All 53 Python and 16 Node tests passed. [Validation](rows-v3.md) recovered 20/20 fixes with 0/22 false alarms and 18 prompts. Parent and all OCR reports replayed unchanged. Holdout sealed. No training, cloud or paid services.

## 2026-12-26 · Evaluate · Day 14 planning

- Chat `01a28a32-bb72-7342-a469-3ba0c5370f5d`, gpt-6.3-astra, Medium (thread metadata) for browser parity, robustness and evaluation boundaries.
- Done when [Day 14](day14-plan.md) defines replay, live routing, failure cases and measurable acceptance criteria.
- Plan written against `cedfd9e`. No implementation commit, experiment or holdout access.

## 2026-12-26 · Evaluate · Day 14 browser fallback

- Chat `01a28a32-bb72-7342-a469-3ba0c5370f5d`, gpt-6.3-astra, Medium (thread metadata) for cross-runtime comparison, source integrity and browser robustness.
- Done when replay matches Day 13, fresh routes retain the clean results, safety fixtures pass and earlier reports reproduce unchanged.
- Verified [e11902c](https://github.com/elamaran25/ClaimCheck/commit/e11902ce98e6e96e2221d7a1b6ca4fef93cbc833) on origin/main. All 57 Python and 21 Node tests passed. Interactive smoke passed. [Browser comparison](browser-v4.md) retained 20/20 fixes, 0/22 false alarms and 18 prompts. Parent and all OCR reports replayed unchanged. Holdout sealed. No training, cloud or paid services.
