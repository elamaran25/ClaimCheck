# Clean development snapshot · clean-v1

The snapshot is a local, integrity-checked selection from [photo-dev-v1](photo-dev.md) for synthetic English evaluation. It inherits [truth](truth-dev.md), [print](print-dev.md), their rights and the [audit exclusions](audit-dev.md). No new data, fonts or permission to distribute. Keep the Vera notice with the parent. This selection covers the clean PDF rasters only. Simulated photos still require readability review.

Seed `20261215`. Default generator settings. The [seal builder](../data/seal.py) joins the native heading route, clean JPEG digest and location, source inventory, extraction target, pair ID and independent ledger. Split membership is restricted to Lotus and Cedar for train, Indigo and Saffron for validation. Unknown families fail closed. Each split contains 42 claims, 166 pages and 108 distinct images. Repeated images within claim pairs must agree on every extraction target. Retain all claims for scoring. Layout similarity within a split does not imply identical values.

| Artifact | SHA-256 |
|---|---|
| Source photo manifest | `3a043dfaaf3ff3e7e2c26dd0c73fc33c6dce2b6f18505bf1b973ccf9db01ffd4` |
| Train | `f0ab403307b2638c015d1a9ccd1fe47aae92124ae5d1008576536b611c6e05dc` |
| Validation | `8d02b41ec6bd4febaba81df13cfa7254677769aedaa21b71d1b0b611f94cb91e` |
| Snapshot manifest | `3e7b379e9ac48e5b4730529bb764414763ebeaae0249547acb04c66dbe1cbab0` |

## Rebuild and verify

Use the pinned project environment from the repository root.

```sh
python -m data.generate
python -m data.render
python -m data.photo
python -m data.audit
python -m data.seal
python -m ml.evaluate
python -m unittest discover -s tests -v
```

Rebuilding compares existing bytes and rejects a conflict. The ignored `runs/clean-v1/` directory contains both split files and the manifest. The parent runner verifies the pinned manifest, validation split and referenced image bytes before inference. A changed dataset needs a new version and new baseline.

**Scope of the seal.** The digests detect changes. They do not provide access control. The development generator declares reserved family names only. Test records are excluded, never opened by the runner and never scored. Independent custody and sealing of actual held-out layouts and labels remain unverified. This snapshot alone cannot pass Gate B.
