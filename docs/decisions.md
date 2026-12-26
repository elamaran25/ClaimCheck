# Decision log

## 2026-12-12 · Understand · Proposed for approval

| Choice | Alternatives considered | Reason |
|---|---|---|
| Freeze schema and claim truth before rendering | Label pages manually or generate examples with an LLM | Reproducible labels and deliberate discrepancies can be audited independently |
| Split by template family and keep clean and altered pairs together | Random page split | Avoid leakage through layout, patient facts and photo variants |
| Use explicit references and a confirmed checklist | Universal insurer checklist | Missing papers need a defensible evidence source |
| Try Qwen3.5-0.8B first and retain a smaller LFM option | OCR-only pipeline or larger primary model | Direct structured output is the target. Free GPU fit remains untested. See [sources](PLAN.md#platform-and-model-selection) |
| Compare to the untouched parent and a larger reference separately | Compare only to the parent | Improvement after tuning and competitiveness are different claims |
| Decide on validation, reserve test for release | Select checkpoints on test results | Keep an independent estimate and avoid tuning on test templates |
| Time full updates on Kaggle before committing the training window | Start a full run immediately or silently substitute LoRA | Bound quota risk and preserve the stated experiment |
| Live browser processing on a free static host | Cached predictions or a local-only release | The entrant requires fresh uploads to work at the public URL. Browser execution avoids sending documents to an inference service |

## 2026-12-12 · Understand · Revision

- Use the project-defined stages in [the calendar](PLAN.md#work-calendar) instead of waiting for official intermediate labels. The entrant authorised this choice.
- Count the confirmed workshop date as day 1. Target 10 January 2027 instead of relying on an unverified final-hour cutoff on 12 January.
- Separate model selection from browser feasibility. A validated OCR parser can process new inputs if the VLM cannot run on a device. Disclose which engine ran and score each separately.
- Use synthetic held-out layouts and physical recaptures where feasible. No consented data is available. Public examples inform schema research only until rights and suitability are established.

Workflow approved. Exact checklist, device budgets, equivalence margin and portal cutoff remain open.

## 2026-12-12 · Design · Repository and contracts

- Initialise main and track origin after verifying no remote heads. Use narrow staging and reviewed pushes instead of automatic staging to minimise accidental inclusion of sensitive inputs.
- Generate both schemas from strict Pydantic models instead of maintaining parallel definitions. Test generated files against imports to catch drift.
- Keep source IDs outside model outputs and reject duplicate page locations. Preserve contradictory printed facts for deterministic comparison instead of rejecting the claim at ingestion.

## 2026-12-14 · Design · Gate A approved

- Freeze the [paired protocol](baseline.md) before predictions. Family resampling preserves layout correlation that independent page sampling would miss. A small reference deficit is tolerable only with downstream safeguards.
- Limit missing-paper fixes to explicit evidence or a confirmed checklist. Insurer-wide assumptions risk false alarms. Require verification for ambiguous inventory.
- Proceed with browser-local PDF text and worker OCR as a candidate fallback. The [probe](probe.md) establishes basic feasibility. Defer engine selection until validation and browser timing, as a server would introduce document transfer.

## 2026-12-14 · Design · Visual comparison

Show the OCR canvas and actual JPEG beside extracted text instead of reconstructing previews from labels. Crop whitespace by default and offer full pages for inspection.

## 2026-12-14 · Design · Hospital scans

Use paired raster images and whole-page OCR instead of native PDF text or known field crops to expose segmentation and decimal errors. Keep unfiltered results visible alongside exploratory filtering. A single synthetic layout cannot justify production defaults.

## 2026-12-14 · Design · Local vision comparison

Use local Ollama and the same label parser to isolate transcription differences without cloud inference or exposing the answer key. Keep filtered OCR separate because its inputs differ. A slow first request and an identity error warrant broader validation before engine selection.

## 2026-12-15 · Generate · Development fixtures

Reserve template lineages before sampling and derive claim facts from family, seed, case and repetition. Random page splits could leak related entities and layouts. Leave test families as placeholders until sealing. Keep edit expectations separate from page labels so later rules can be evaluated independently. Include isolated edits for diagnosis and the combined invoice and missing-report scenario for the planned demo. See the [data card](truth-dev.md).

## 2026-12-16 · Generate · Day 6

Use ReportLab with bundled Vera fonts for [development PDFs](print-dev.md). Direct drawing preserves the generator's explicit page breaks and gives precise field rectangles without depending on HTML print pagination or installed system fonts. The trade-off is fixed layouts sized for the current fixtures. Reject overflow. Use an opaque mark for unreadable totals to avoid leaving selectable text beneath an overlay. Treat that obvious cue separately from realistic photo degradation.

## 2026-12-17 · Generate · Day 7

Combine seeded camera effects into severity levels to keep comparison sets manageable. Store quadrilateral field locations because axis-aligned boxes lose orientation under perspective. Cover selected source pixels before interpolation and clear the corresponding label. The artificial mask makes this case testable. Flag camera labels for review because blur and lighting alone cannot establish which other fields a reader can recover.

## 2026-12-18 · Generate · Day 8

Retain unchanged pages in paired claim inventories so missing-paper checks see the complete folder. Block exact copies outside pairs and flag cross-split perceptual matches. Use the [audit threshold](audit-dev.md) for review. Automatically deleting similar pages could erase a changed amount on the same form. Keep camera views excluded pending individual review.

## 2026-12-20 · Evaluate · Day 9

Evaluate heading routing separately from gold-field rules so a route failure cannot hide a rule defect. Support the joined hospital and heading line observed on Cedar. Require explicit inventory and arithmetic confirmations instead of assuming completeness from extracted rows. Limit missing-report decisions to explicit synthetic report IDs because a free-text test name can refer to multiple documents. Keep the [frozen counting protocol](baseline.md).

## 2026-12-21 · Evaluate · Day 10

Freeze [clean development rasters](clean-v1.md) and keep flagged camera views excluded. Preserve paired claims and reuse identical image and type requests to avoid redundant generation. Report shared batch timing separately from interactive latency. Use the original publisher checkpoint instead of the quantised probe. Preserve [strict failures](parent-v1.md) without post hoc conversion or retries. A family reservation alone cannot attest to independent test custody. Keep Gate B open.

## 2026-12-23 · Evaluate · Day 10 follow-up

Use a user-held offline passphrase and encrypted synthetic archive instead of a plaintext folder, committed key or placeholder reservation. Keep the seed and sampled layouts inside the archive. Use a pinned receipt for routine checks. Treat Gate B as a data and baseline milestone only. Preserve strict validation failures and diagnose saved outputs without retries or conversion. See [limits and custody](holdout-v1.md).

## 2026-12-23 · Evaluate · Day 11 planning

Plan browser OCR first with the same native routes and strict scoring. Keep a revised parent prompt separate because changing it would require a new baseline. Record the larger reference as inconclusive if unavailable locally.

## 2026-12-23 · Evaluate · Day 11 execution

Keep Qwen3.5-0.8B as the parent. Choose narrow-rule removal from train results. Keep browser OCR as a review candidate because missed invoice rows and identifier errors caused false fixes. Defer the larger reference because its original weights exceed available GPU memory and the checkpoint is absent from checked locations. See [comparison](browser-v1.md).

## 2026-12-23 · Train · Day 12 planning only

Hold the standard local full-model AdamW pilot. Persistent state exceeds local VRAM even under the optimistic half-state assumption. Free host memory also rules out straightforward FP32 optimizer offload at inspection. Keep a separately approved larger-memory pilot and train-only OCR safeguards as alternatives. See [Day 12 plan](day12-plan.md).

## 2026-12-25 · Day 12 · Offline preflight

Retain the original resolution and token cap for future pilot planning. Every compact train target fits. Reduced sequence length would not address the persistent optimizer memory limit.

## 2026-12-25 · Evaluate · Day 12 OCR fallback

Keep [fallback v2](fallback-v2.md) experimental. Use uncertain row counts to withhold subtotal fixes and leave total arithmetic independent. Preserve disagreement evidence for human verification. The guard routed every Indigo invoice to review and cost one genuine fix. Do not replace the frozen browser comparison or tune the detector against validation.

## 2026-12-25 · Evaluate · Day 13 planning

Plan to infer columns from printed headers and check each parsed row against image evidence. Fixed coordinates over-deferred on one family. Loosening the count threshold could hide dropped rows. Keep uncertain subtotals under review and [compare separately](day13-plan.md) before integration.

## 2026-12-26 · Evaluate · Day 13 invoice rows

Advance the [row detector](rows-v3.md) to integration testing. Evidence for individual rows restored the missing subtotal while retaining review for incomplete invoices. Relaxing the old count threshold would leave compensating omissions and duplicates unchecked. Keep deployment pending browser tests and evidence beyond reused clean validation families.

## 2026-12-26 · Evaluate · Day 14 planning

Separate archived browser replay, fresh recognition with a fixed route and live routing to isolate differences from [Day 13](rows-v3.md). Use flagged training camera views for unscored stress tests only. Their clean labels may no longer describe visible evidence. Keep [formal timing](baseline.md) separate from probe measurements.

## 2026-12-26 · Evaluate · Day 14 browser fallback

Advance the [browser fallback](browser-v4.md) to mixed-file testing. Reuse OCR for identical pixels while retaining the original page identity for every claim. An early practice join lost these distinctions. Live heading routing retained every clean result, so the viewer can operate without a saved route. Keep the timing gate open until mixed folders are measured. Do not score flagged camera views.
