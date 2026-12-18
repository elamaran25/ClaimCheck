# Synthetic claim data card · truth-dev-v1

Use these fictional English JSON folders for generator checks and layout development. No real records, outside datasets, fonts or models are used. The project created the fixtures for internal development. No external distribution licence has been granted. Names and IDs use conspicuous demo markers. This small fixed vocabulary cannot establish performance on real documents.

Run `python -m data.generate` from the repository root with the contract dependencies. The default seed is `20261215` with one pass per development family. Override with `--seed` and `--repeats`. Each run stores a manifest and claims under ignored `data/generated/truth-dev-v1/<manifest SHA-256>/`. Regeneration checks existing bytes and refuses conflicting files. The default manifest digest is `1ec9f5256d80edd64ef55037990bd5871ba7a879dfd3309d82f938d9ede75a21`.

The manifest records the family registry, settings, coverage by page type and finding, file hashes and pair links. Each family is a reserved layout lineage. Inherit its split for all future variants. Test entries are placeholders only. No test layouts or labels are generated. There are no image transforms yet.

Each record points to a v1 claim. Only page extractions are model targets. Keep the manifest away from model inputs. A clean record points to itself via `clean_id`. Its partner has fresh source IDs. The continuation control stands alone with repeated headers and totals only on the final page. Treat the folder as a complete inventory for one confirmed encounter with additive invoice arithmetic.

The independent edit ledger in `expected` gives rule, target, page IDs and extraction-relative paths with zero-based array indexes. Identity groups cite all readings. The line-sum case changes one charge and its rate together. The combined case changes the printed total and omits the referenced report. Missing-paper evidence lists only remaining pages. Count `please_verify` separately from fixes. The unreadable total simulates obscured evidence before rendering.

The tests independently check these fixtures. See [printed alignment](print-dev.md) and the [development audit](audit-dev.md). Production rule evaluation and sealing remain open.
