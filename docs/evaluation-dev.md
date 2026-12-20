# Day 9 · Evaluation harness · 20 December 2026

**The deterministic rules passed the development oracle.** The oracle supplies the correct extracted fields. These results measure rule behaviour, source links and scorer consistency. They provide no evidence of image extraction accuracy.

## Reproduce

Run in the pinned project environment from the repository root.

```sh
python -m ml.evaluate
python -m unittest discover -s tests -v
```

[Evaluation](../ml/evaluate.py) rebuilds the default [development claims](truth-dev.md) and [PDFs](print-dev.md) in memory. It classifies native PDF text separately, runs the rules on validated gold claims and checks the complete multiset of findings against the generator's mutation ledger. An extra finding, missing verification prompt or incorrect evidence stops the run. It then scores a round trip of the gold extraction JSON. The runner emits aggregate JSON only.

| Development check | Train | Validation |
|---|---:|---:|
| Native text routes correct / pages | 166 / 166 | 166 / 166 |
| Gold scalar hits / eligible | 1,832 / 1,832 | 1,832 / 1,832 |
| Exact fixes matched / planted | 20 / 20 | 20 / 20 |
| Clean claims with false fixes / clean claims | 0 / 22 | 0 / 22 |
| Unmatched fixes / claims | 0 / 42 | 0 / 42 |
| Wrong evidence links | 0 | 0 |
| Verification prompts matched / emitted | 2 / 2 | 2 / 2 |

The initial router recognised 83 of 166 train pages. PDFium joined Cedar's hospital name and heading. The revised router accepts a hospital prefix and a continuation suffix. Results above use that revision. These are synthetic development measurements on familiar headings. No scanned pages, camera views, reserved layouts, models or real documents were evaluated.

## Using the checks

[Classify](../ml/checks.py) takes page text only. Missing or competing opening headings return `unknown`. Keep native routing separate from extraction scores. Passing native text checks cannot establish OCR quality.

Call `check(claim, encounter=True, complete=True, additive=True)` only when the folder represents one confirmed encounter, the inventory and invoice lines are complete and the printed invoice uses the supported additive equations. The development generator guarantees those preconditions. Otherwise leave the corresponding flags false. The rules never infer them from gold labels or model confidence.

Identity comparisons preserve case and leading zeros. Dates use ordered endpoints. A single invoice can span contiguous pages of one file with summaries on the last page. Missing operands never become zero. Only the fixture's explicit `LAB-` identifiers with an alphanumeric suffix support missing-report findings. Other references require verification. No insurer checklist is inferred. Evidence paths are relative to the page extraction. Missing reports also cite the complete page inventory.

## Scoring predictions

Use [score_claim](../ml/scoring.py) once per trusted claim with its page-ID-to-raw-extraction-JSON mapping, independent expected ledger, family, degradation and confirmed flags. A missing key means no output. Use Python `None` for timeout. Reject unexpected page IDs. The caller owns page locations. A model-supplied page wrapper is invalid. Failed pages remain in the inventory as unknown for downstream checks. Valid wrong-type pages retain their predicted type for the rules.

The returned counters follow the [frozen protocol](baseline.md). Sum counters before dividing. Use `ratio` for unavailable denominators. Inspect status and route counts alongside continuation errors on valid same-type pages. Field groups expose hits and eligible counts by type, family, degradation and indexed path. Extra rows and populated absent or uncertain fields are separate. Match evidence and required inventory as sets within each claim. Duplicates cannot earn repeat credit. Wrong links count incorrect evidence or inventory for a planted rule and target. Claims with a verification ledger entry are excluded from clean controls.

Gate B remains open. Keep [Day 8 exclusions](audit-dev.md), seal eligible data separately and obtain approval before any model work. No parent baseline, timing comparison or training result exists from this run.
