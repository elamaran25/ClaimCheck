# AGENTS.md: ClaimCheck Dry Run

## Product
A web app that checks Indian hospitalisation reimbursement claim documents before submission. It reports mismatches, missing papers and unclear items, each linked to its source page.

## Out of scope (v1)
Claim submission, approval predictions, medical advice, policy scoring, price-fairness checks, handwriting, non-English documents.

## Architecture
1. Classify each page by document type.
2. A small vision-language model extracts fields as schema-validated JSON.
3. Deterministic code cross-checks the fields.
4. An LLM may match item names and word explanations. It never decides dates, totals or presence.
5. When unsure, show "please verify". Never invent a value.

## Data rules
- Synthetic data by default. Every name, ID and hospital is fictional.
- No employer data, code, prompts or internal documents.
- Never commit real patient documents, secrets or API keys.
- Split train/validation/test by TEMPLATE, not by page. Test templates are never used in training or tuning.
- Every dataset version has a generator seed, manifest and dataset card.
- Check the licence of every model, font and dataset before using or releasing it.

## Working rules
- Plan first. Wait for approval before large changes, downloads, paid services, training runs or anything published.
- One task per chat, with a written "done" condition.
- Add tests with each feature. Run them before saying a task is done.
- Small commits with clear messages. Never rewrite history.
- For approved project work, review staged paths and diffs, commit each coherent change, push to origin and verify the remote branch. Record implementation hashes in a follow-up evidence commit. Never push private inputs or unreviewed outputs.
- Report only numbers produced by a script in this repo. Say what was not verified.

## Tracking (required after every task)
- `docs/evidence.md`: date, lifecycle stage, task, chat ID, model, reasoning effort and why, result, commit hash.
- `docs/decisions.md`: choice, alternatives, reason.
- `docs/experiments.md`: run ID, data version, base model, settings, GPU hours, metrics.
- `docs/PLAN.md`: keep task status current.

Do not invent a chat ID or model name. Ask if you cannot see it.

## Layout
`app/` `ml/` `data/` (generators; large outputs ignored by git) `tests/` `docs/`

## Commands
- Install contract dependencies in an isolated environment with `python -m pip install -r requirements.txt`.
- Regenerate schemas with `python -m ml.contracts`.
- Test with `python -m unittest discover -s tests -v`.
