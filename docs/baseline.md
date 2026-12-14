# Baseline protocol v1 · frozen 14 December 2026

Gate A covers [contract fixtures](contracts.md), these choices and a local text smoke test. It makes no accuracy or production speed claim. Change this protocol only by dated decision before looking at scores. A changed comparison requires a fresh baseline.

## Inputs and run order

- Use synthetic English [v1 claims](contracts.md). Assign whole template families before sampling. Keep derivatives, related entities, pairs and recaptures together. Block crossed families, duplicates and unreviewed licences at Gate B. Freeze seed, manifest, dataset card, coverage and split hashes. Keep test families, images and labels sealed through model selection.
- Run deterministic rules on gold JSON against the independent mutation ledger first. Require every intended fix with exact evidence and no extras, including clean, uncertain and continuation controls. Resolve discrepancies before scoring.
- Before **any** updates or pilot, capture untouched Qwen3.5-0.8B validation predictions. Repeat for a replacement parent. Run gold-type extraction and separately the full routed pipeline. Use full pipeline scores for decisions. Compare the challenger, frozen Qwen3.5-4B reference if available and live OCR parser on identical inputs. Label missing comparisons inconclusive.
- Freeze the prompt and image configuration before inference. Ask for only the v1 extraction object for the supplied type, printed order and states, no inferred values. Use greedy decoding, one attempt, no repair. Pin exact prompt bytes, revisions, processor, resolution and token limits, route, normaliser, rules, seed, runtime, device and scorer commit in the run manifest. Keep raw predictions, validation failures, per-page times and paired scores keyed by opaque IDs outside Git. Share reviewed aggregates only.
- Select on validation. Freeze engines and settings before a single paired test evaluation. Require a confirmed parent win again for release. Never tune on test. Report private data separately if permitted.

## Counting

Primary score is micro accuracy over gold scalar fields in state `read`, including row cells and references. Count one hit for the same page, path, read state and exact normalised value. Use Unicode NFC, trim and collapse whitespace, preserve case, punctuation and leading zeros, compare decimal quantities exactly, dates as ISO days and amounts in integer paise. Pair rows by page, array name and printed index without reuse or reordering. Report extra rows and populated predictions on absent or uncertain fields separately.

Missing, invalid, timed out, wrong-type and unknown predictions miss every eligible field on that page. Validate with the strict contract and original source inventory. Report routing confusion including unknown, continuation errors, invalid outputs and abstentions per page. Break down by type, degradation, family and critical field. Show numerators and denominators. Empty denominators are unavailable and block required checks.

Match each fix once by claim, rule, target and exact set of page IDs and field paths plus inventory where required. Duplicate or wrong-link fixes are unmatched. Recall is matched fixes over planted fixes. False alarm rate is clean claims with any incorrect fix over clean claims. Report unmatched fixes per claim, wrong links and verification prompts separately. “Please verify” never catches a planted fix.

## Deterministic rules

| Rule | Preconditions and evidence | Action |
|---|---|---|
| Identity | Same confirmed encounter group, differing printed patient names or encounter IDs. Cite both fields | Verify the documents belong together |
| Date order | Admission after discharge, service start after end or collection after report. Cite both endpoints | Check the printed dates |
| Bill sum | Complete single invoice, all lines present, explicit additive arithmetic. Compare sum of line amounts to subtotal, then subtotal minus discount plus tax to total. Cite all operands and result for each failed equation | Verify the invoice with issuer |
| Missing paper | Explicit unique reference such as report ID or user-confirmed checklist item, no match in complete classified inventory. Cite reference and inventory or checklist assumption and inventory | Add or confirm the paper |

Group repeated evidence for the same target. Skip optional unprinted operands unless the printed equation explicitly omits them. Never assume zero. Uncertain reads, incomplete continuations, ambiguous matches, unmatched possible pages or unsupported arithmetic require verification where they affect a check. Empty arrays alone prove nothing. No default insurer requirements. LLM wording cannot change a decision.

## Decision and timing

Compute candidate minus comparator on paired claims. Resample whole validation families with replacement, keeping all pages and pairs, using Python Random(314159), sorted family IDs and 10,000 draws of the original family count. Recompute pooled differences and report nearest-rank 2.5th and 97.5th percentiles. Repeat independently for release. Require multiple families and complete paired evidence.

Gate C requires the lower field accuracy bound above zero, no family accuracy loss, no lower pooled recall, no higher clean false alarm rate or wrong-link count and no lower accuracy on each patient name, encounter ID, date and bill total field. Require verified full updates and timing compliance. Ties or missing evidence retain the parent, then validated OCR if needed. For competitiveness against the larger reference require the lower bound strictly above −2 percentage points with the same downstream and critical-field guardrails. This tolerates a small overall gap without trading away critical facts.

For each target device and engine use the same frozen five-page folders (native bill and discharge PDF, scanned report PDF, prescription and bill JPEGs). Time at least 20 folders per condition in manifest order, sequential pages, monotonic clock. Cold starts at navigation with fresh profile and immediate automated input, warm at file selection with loaded engine and fresh inputs. Stop at linked findings. Include loading, decode, routing, inference and checks. Also record load and per-page stages separately. Report nearest-rank median and p95, hardware, network and failures. Timeouts count as failures and block a pass. Require p95 at most 30 seconds warm and 60 seconds cold for interactive review. Score browser exports independently. The [probe](probe.md) only tests text feasibility.

## Source register

Maintain one row per proposed source before intake. Record reviewer, date, permission evidence and deletion completion at review. Unknown rights block intake.

| Source / owner | Licence and consent | Geography / format / labels | Allowed use | Retention and deletion |
|---|---|---|---|---|
| Probe / project | Original synthetic content, no participants | Fictional English PDF and JPEG, expected token | Smoke test only | In memory until reset, retain sanitised report |
| External records / none approved | No permission | Indian claims sought, labels unverified | No intake | Keep nothing |

Screen [research leads](PLAN.md#evaluation-data-research) on Day 8. No outreach, employer material or patient uploads.
