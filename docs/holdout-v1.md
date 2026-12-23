# Day 10 · Offline synthetic holdout · 23 December 2026

**Gate B passed for the local synthetic workflow.** The [development snapshot](clean-v1.md) rebuilt unchanged. The [original validation result](parent-v1.md) replayed unchanged. The team now has an encrypted test split under user custody. No model saw the held-out pages. Training and release require separate approval.

## Dataset card

The [offline generator](../data/holdout.py) draws a fresh private seed and builds the reserved families with a separate PDF layout engine. It reuses the project's synthetic fact and edit logic. Independence covers layout assignment, seed, entities and exclusion from development. Shared vocabulary and error patterns limit generalisation. This is a local synthetic test, with no third-party data or independent external audit.

The private manifest holds the seed, sampled layouts, coverage, pair links, hashes, claim labels and expected evidence. The archive includes PDFs, clean JPEGs, the card and the bundled Vera notice. Use the original project fixtures for final evaluation only. Keep the [existing font and dependency notices](print-dev.md). No distribution rights are assumed.

Before sealing, the generator validated claim schemas, text bounds, presence of printed values, entity separation and exact and perceptual image separation against the pinned clean development inventory. It rejected conflicting repeats. These checks cannot prove human readability. Visual checks used disposable practice invoices only. No held-out page, value, seed, score or sampled template was displayed.

## Custody and verification

Keep both files in ignored `data/eval_private/holdout-v1/`. Back up `sealed.bin` and `receipt.json` together offline, separately from the passphrase. Neither the archive nor a recovery key is in Git. No external backup was verified. Losing the archive or passphrase prevents recovery of this exact test set.

Run these checks in the project environment without entering the passphrase.

```sh
python -m data.check_seal
python -m ml.diagnose
python -m unittest discover -s tests -v
```

The [receipt check](../data/check_seal.py) compares the local receipt and ciphertext to the pinned commitment `5c37531072d51fae0e13ba2aa7de8aa73820416e5655ebd80ac048c47bc449ed`. Stop on mismatch. Do not regenerate to replace a failed seal.

The local dialog accepted the user's passphrase twice. [Vault code](../data/vault.py) uses scrypt and PowerShell's .NET AES-GCM implementation. The process authenticated a round trip in memory and checked bytes after writing. The project writes no plaintext archive or passphrase file. The workstation and running processes must be trusted. This does not isolate the user account from the host administrator.

For the single approved final evaluation, freeze models and settings before unlocking and have the custodian check the receipt. The versioned envelope contains a magic prefix, salt, nonce, encrypted ZIP and authentication tag. The verification helper returns only a digest. A release evaluator that consumes authenticated data in memory is still future work. Keep the test split outside prompt selection, model tuning and debugging.

## Baseline diagnosis

[Read-only diagnostics](../ml/diagnose.py) compare settings and report hashes, replay the scorer and inspect the original text and outputs. Counts use distinct requests, so paired pages sharing an image and type count once.

| Observation | Count |
|---|---:|
| Expected prompt present and requested type returned | 108 / 108 |
| Plain patient name where a field object was required | 97 / 108 |
| Prescription containing only type and continuation | 11 / 26 prescriptions |
| Merged hospital and invoice identifier | 27 / 34 bills |
| Merged hospital and report identifier | 4 / 24 reports |
| Missing required fields | 42 / 108 |

Categories overlap. No saved batch reached the token cap. A plain patient name alone fails the contract. The remaining outputs omitted all prescription fields beyond the header. The prompt lists adjacent field names separated by spaces and shows an isolated scalar example. These are plausible contributors to key merging and flattening. Their causal effect is untested. The failure establishes a formatting problem, with transcription accuracy still unknown.

Any future comparison should use a separate run ID, explicit key boundaries and a full contract-shaped example on development data. Follow the [frozen protocol](baseline.md) and establish a fresh comparison if the prompt changes. Preserve the original strict scores.
