# Extraction contract v1

The source of truth is [ml/contracts.py](../ml/contracts.py). The generated [page schema](../schemas/v1/page.schema.json) and [claim schema](../schemas/v1/claim.schema.json) use JSON Schema 2020-12. Regenerate both after editing the models. Use Claim.model_validate_json for the JSON boundary.

## Source links

The app assigns opaque claim, file and page IDs and a one-based page number. Only the extraction object is a model target. Each field inherits its enclosing page. A claim must have at least one page. Each page ID and each file ID plus page number pair must be unique within a claim. The Python validator enforces these cross-record checks. A browser consumer must implement them explicitly and check page locations against its own file inventory.

## Printed values

Every expected scalar is required. A read field contains a raw printed string and a normalised value. For example, a bill total printed as 123.45 becomes `{"state":"read","raw":"123.45","value":12345}`. Use integer paise for nonnegative amounts, positive-magnitude discounts, decimal strings for quantities, ISO calendar dates and strings for identifiers. Preserve leading zeros. Unsupported formats need verification.

Absent fields have null raw and value. Unreadable, ambiguous and conflicting fields retain any available raw text and always have null value. Empty arrays mean no rows extracted on this page. They cannot establish that no document or item exists. Keep continuation pages separate and never copy missing header values from another page. Use unknown for unsupported or uncertain page types.

## Boundary with deterministic checks

Keep contradictory dates and mismatched totals as printed. Later rules compare evidence, attach all relevant page IDs and the field paths, and request verification when inputs are uncertain. Missing papers need an explicit reference or confirmed checklist plus the inventory. Contract validation alone cannot verify transcription, field normalisation, arithmetic, completeness or clinical meaning.

## Reproduce from the repository root

Use Python 3.11+ in an isolated environment. Install with `python -m pip install -r requirements.txt`. Export with `python -m ml.contracts`. Run `python -m unittest discover -s tests -v` to check synthetic examples and schema drift.
