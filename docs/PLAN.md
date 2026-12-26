# ClaimCheck Dry Run · 30-day plan

**Status** — Workflow approved 12 December 2026. Understand complete. Design complete. Gate A passed 14 December under conditional approval after [contract](contracts.md) tests and the [desktop probe](probe.md). [Baseline protocol](baseline.md) frozen. Days 4–5 complete on 15 December. See the [synthetic data card](truth-dev.md). Day 6 [development PDFs](print-dev.md) complete on 16 December. Day 7 [simulated photos](photo-dev.md) complete on 17 December. Day 8 [development audit](audit-dev.md) complete on 18 December. Day 9 [oracle and scoring harness](evaluation-dev.md) complete on 20 December. Day 10 [development seal](clean-v1.md) and [untouched parent baseline](parent-v1.md) recorded on 21 December. All validation pages failed the strict contract. Gate B passed for local synthetic data on 23 December after [offline sealing and diagnosis](holdout-v1.md). Day 11 [browser comparison](browser-v1.md) complete on 23 December. Larger reference unavailable. [Day 12 feasibility and offline preflight](day12-plan.md) complete on 25 December. [Day 12 OCR fallback](fallback-v2.md) evaluated separately. Adoption deferred because recall fell. [Day 13 invoice row detection](rows-v3.md) passed clean validation on 26 December. [Day 14 browser integration](browser-v4.md) passed clean parity on 26 December. Mixed-file robustness and formal timing remain open. Local full-model AdamW pilot on hold for memory and separate approval. Workshop on 12 December 2026 confirmed by the entrant. Screenshots specify one month from the workshop, so the expected deadline is 12 January 2027. Exact portal cutoff and timezone remain unverified. Count the workshop as day 1 and target submission on 10 January 2027, using IST for planning.

**Project lifecycle** — Understand → Design → Generate → Evaluate → Train → Build → Deploy → Automate. The entrant authorised these engineering stages. The screenshots confirm the endpoints and stage count only. Link each stage to the task, decision, artefact and verification in the Evidence Pack.

**Outcome** — A family uploads typed or printed English bills, prescriptions, reports and discharge summaries as photos or PDFs. The app identifies each page, extracts structured facts and shows a fix list and document checklist. Clicking a finding opens its evidence. Unclear evidence gets “please verify”. No submission, approval prediction, medical advice, policy scoring, price judgements, handwriting or non-English extraction.

**This planning task is done when** the project stage mapping, dated decisions, evidence, evaluation protocol, platform choices and gate actions are recorded for approval. Each later row is a separate chat with its own acceptance check. Add and run tests with each feature. Log results, small commit hashes and status after each task. Approval is required before large changes, downloads, training runs, spending or publication.

## Work calendar

Proposed Codex selection is Astra 6.3 (user-reported label), default Medium, subject to picker availability. H means high effort for ambiguous contracts, leakage, evaluation and release risk. M means medium for bounded builds and tests. L means low for mechanical documentation. Record actual UI model and effort separately. These are engineering choices, independent of the extraction model.

| Day · date (IST) | Stage | Est. days | Deliverable | Done check | Codex feature | Model / effort |
|---|---|---:|---|---|---|---|
| 1 · 12 Dec | Understand | 1 | Scope, data-source research and example claims | Each expected finding has evidence and a correction action. Source screening and data gaps logged | Chat, web research and AGENTS.md | Astra 6.3 M |
| 2 · 13 Dec | Design | 1 | Versioned page schemas and claim contract | Valid, invalid, null and continuation fixtures pass for every type | Workspace edits and tests | Astra 6.3 H |
| 3 · 14 Dec | Design | 1 | Baseline protocol, rules and browser feasibility probe | Fresh PDF and photo produce text on target device. Gate A signed off | Plan and diff review | Astra 6.3 H |
| 4–5 · 15 Dec–16 Dec | Generate | 2 | Seeded claim builder, split registry, clean and altered pairs | Regeneration reproduces truth and each alteration has a unique expected finding | Local edits and terminal tests | Astra 6.3 H |
| 6 · 17 Dec | Generate | 1 | Layout families and PDFs (complete) | Printed fields and page links verified, licences recorded | Browser inspection and tests | Astra 6.3 M |
| 7 · 18 Dec | Generate | 1 | Phone-photo variants (complete) | Page links verified, deliberately covered fields marked unreadable | Image inspection and tests | Astra 6.3 M |
| 8 · 19 Dec | Generate | 1 | Dataset audit, manifest and card | Automated leak and duplicate checks catch deliberately bad fixtures. Review source rights and train/dev contact sheets | Terminal and image inspection | Astra 6.3 H |
| 9 · 20 Dec | Evaluate | 1 | Minimal classifier, deterministic checks and scoring harness | Oracle JSON recovers intended findings. Invalid outputs and abstentions count correctly | Test generation and review | Astra 6.3 H |
| 10 · 21 Dec | Evaluate | 1 | Sealed dataset v1 and untouched parent predictions | Gate B passes. Raw outputs, timing and validation report saved before training | Terminal and file review | Astra 6.3 H |
| 11 · 22 Dec | Evaluate | 1 | Larger reference and browser OCR comparison | Browser path scored on validation. Record any missing reference. Parent selected and baselined | Notebook review | Astra 6.3 M |
| 12 · 23 Dec | Train | 1 | Approved timed full-update pilot | Memory, step time, gradients, parameter changes, checkpoint resume and quota projection logged | Notebook diagnosis | Astra 6.3 H |
| 13–15 · 24 Dec–26 Dec | Train | 3 | Approved full run or fallback integration | Checkpoint reloads or frozen path works. Check browser export support before integration | Log analysis and code edits | Astra 6.3 H |
| 16–17 · 27 Dec–28 Dec | Train | 2 | Paired validation report and model choice | Gate C decision reproducible from saved outputs with no locked-test access | Results analysis and review | Astra 6.3 H |
| 18–19 · 29 Dec–30 Dec | Build | 2 | Browser file selection, rasterisation, page routing and extraction | Mixed files, rotation, corrupt input and unsupported pages handled. Temporary files cleared | App edits and integration tests | Astra 6.3 M |
| 20–21 · 31 Dec–1 Jan | Build | 2 | Cross-page checks, fix list and checklist | Clean, altered and uncertain claims pass. Each link opens correct page or inventory | Browser tests and review | Astra 6.3 H |
| 22 · 2 Jan | Build | 1 | Usability and privacy pass | Keyboard and mobile walkthrough works. No document contents in logs or cross-session caches | Browser and diff review | Astra 6.3 H |
| 23–24 · 3 Jan–4 Jan | Deploy | 2 | Approved live deployment and runnable build | Gate D passes on unseen uploads from a fresh browser | Browser walkthrough | Astra 6.3 M |
| 25 · 5 Jan | Deploy | 1 | Frozen release evaluation | One locked comparison saved, private evaluation separate if available. No test-driven changes | Terminal and analysis | Astra 6.3 H |
| 26 · 6 Jan | Deploy | 1 | Model release decision and limitations | Licence, provenance, held-out performance and failure cases reviewed. Publish only with approval | Code and card review | Astra 6.3 H |
| 27 · 7 Jan | Automate | 1 | Repeatable CI checks | Synthetic fixtures catch broken schema, split leakage and wrong links without GPU or secrets | Workflow edits and tests | Astra 6.3 M |
| 28 · 8 Jan | Automate | 1 | Evidence Pack index and README | Each stage links to chat, actual model, effort rationale, diff, test and result | Documentation edits | Astra 6.3 L |
| 29 · 9 Jan | Automate | 1 | Clean checkout rehearsal and submission audit | Another environment follows README. Scan history, artefacts and licences. Retest fresh files at public URL | Terminal and code review | Astra 6.3 H |
| 30 · 10 Jan | Automate | 1 | Approved public submission package | Gate E passes and submission receipt recorded or blocker stated | Checklist and browser verification | Astra 6.3 M |

## Gate decisions

| Deadline | Go | If blocked |
|---|---|---|
| A · day 3 | Approve schema fixtures, evidence links, checklist assumptions, split policy, primary metric, guardrails and timing protocol. Verify browser parsing feasibility | Reduce optional fields and rules. Resolve ambiguous truth before bulk rendering |
| B · day 10 | Rebuild v1 from seed, pass QA, lock test and save parent validation baseline | Quarantine failed templates, regenerate and rebaseline. Skip training if the window closes |
| C · day 17 | Full update verified and validation win under the rule below | Ship the unchanged parent with deterministic checks. If unusable, use tested OCR plus parsers and flag unsupported fields. Document negative results |
| D · day 24 | Approved public HTTPS URL passes the live acceptance test below on desktop and mobile | Block release. Fix or switch to validated live OCR, redeploy and retest. Defer optional model publication to protect the live milestone |
| E · day 30 | Verify [public repository](https://github.com/elamaran25/ClaimCheck.git), incremental history, AGENTS.md, complete Evidence Pack, working public URL with fresh-file checks and runnable backup and approved submission | Hold unsafe or unapproved publication. Record missing items and submission status explicitly |

## Day 1 acceptance examples

Use a fictional clean folder where the discharge summary references a report, that report is present and the invoice arithmetic agrees. Expect no fixes. In a paired variant, alter only the invoice total and remove the report. Show the row sum and printed total on the bill page with a request to verify the invoice. Link the missing report to the discharge reference and inventory, with an action to add the document. If the amount is blurred or the possible report cannot be classified, request verification instead of asserting a discrepancy.

## Dataset contract

Start with page JSON. Include stable claim, file and page IDs, type or unknown, printed patient name and encounter ID where present, field state, raw text, normalised value and source page. Keep absent, unreadable and conflicting distinct. Preserve leading zeros. Use integer paise and unambiguous dates, leaving ambiguous values null. Keep injected truth outside model inputs.

| Page type | Typed fields for the first schema |
|---|---|
| Bill | Invoice ID and date, service dates, rows with description, quantity, unit price and amount, subtotal, discounts, tax, total, continuation status |
| Prescription | Date, prescriber, medicine rows with printed strength and quantity |
| Report | Test name, collection and report dates, report ID. No clinical interpretation |
| Discharge summary | Hospital, admission and discharge dates, encounter ID and explicitly referenced documents |

Generate fictional claim facts, then render consistent pages or apply traceable changes before rendering. Include omitted documents, swapped identities, conflicting dates, incorrect explicit sums and clean lookalikes such as discounts and repeated headers. Derive labels from the printed version and expected findings from an independent mutation ledger. A missing paper links to the referring page and uploaded inventory. A generic checklist prompt links to the inventory and states its assumption. Never fabricate a page.

Assign disjoint template families to splits before sampling claims. Keep all related layouts, claim pairs, entities and photo variants together. Vary fonts, tables, page breaks, blur, perspective, skew, shadows and folds. Mark obscured values unreadable. Track seed, version, template lineage, hashes, transforms, licence inventory and coverage by type and error in the manifest and dataset card. Audit schema, totals against intended errors, exact and perceptual duplicates, split intersections and visual alignment. Seal test labels and templates outside development access. Keep consented redacted examples offline, evaluation-only and unpublished. Exclude employer material entirely.

## Evaluation contract

The [frozen scoring and rule specification](baseline.md) governs the summary below.

Before any gradient update, including the pilot, run the original pretrained checkpoint without ClaimCheck tuning. Repeat for any replacement parent. Save revision, prompt, processor, decoding, image budget, hardware, seed, split hashes, raw predictions and scorer version. Compare identical pages with the same routing, normalisation and rules. Score extraction with known page types as well as the end-to-end pipeline. Run rules on gold fields to isolate rule failures.

| Metric | Counting rule |
|---|---|
| Field accuracy | Correct normalised values divided by legible populated gold fields. Missing predictions and invalid JSON lose credit. Match rows one-to-one by fixed keys and order. Report by type, critical field and degradation, plus extra values on absent fields |
| Planted errors caught | Unique planted findings matched by claim, rule and evidence divided by all planted findings. Count each once. “Please verify” is an abstention |
| False alarms | Clean claims with any incorrect fix divided by clean claims. Also report unmatched findings per claim and verification prompts separately |
| Speed | Median and p95 elapsed time per page and per folder from input to findings on named hardware. Separate cold start, model loading and warm inference by engine |

Report routing errors, invalid JSON, abstentions and wrong page links alongside headline metrics. Use paired comparisons grouped by template family, with denominators and uncertainty. Report only outputs from repository scripts. [Development oracle checks](evaluation-dev.md) are available. [Local parent scores](parent-v1.md) are recorded. [Browser OCR](browser-v1.md) scored. Trained challenger comparisons remain pending.

**Day 17 rule** — require higher overall field accuracy than the parent, no lower planted-error recall, no higher clean-claim false-alarm rate, no regression on identity, dates or totals, and compliance with the day 3 latency budget. Treat ties, unstable gains across layouts or incomplete evidence as fallback. Before the full run, time representative short and dense pages including optimizer steps, evaluation and checkpoint overhead. Verify trainable counts and actual updates across all modules. Require projected runtime including recovery margin to fit remaining free quota and a tested resume path.

**Hypothesis and release** — use the approved two percentage point non-inferiority margin. Compare with the larger frozen reference using the same scoring and fixed task prompts. Claim competitiveness only if the paired uncertainty interval excludes a deficit beyond that margin and downstream guardrails hold. Otherwise say inconclusive or report the deficit. Freeze candidates before a single locked evaluation of parent, challenger if eligible and reference. A failed held-out check stops model release. Do not retune against test results. Only propose HF publication after a confirmed held-out win over the parent, reproducible scripts, licence clearance, privacy review and a model card. Report real-style results separately without identifying examples.

## Questions and risks for approval

- Confirm the portal cutoff before submission. Move internal dates earlier if the portal closes sooner.
- Checklist frozen. Use explicit references and a user-confirmed inventory. Never infer insurer requirements or flag a missing document when routing is uncertain.
- Five-page p95 budgets approved at 30 seconds warm and 60 seconds cold. Verify on desktop and mobile before release.
- Confirm free GPU account access and available test devices. Assume no private evaluation data and no paid hosting.
- GitHub had no existing branches. Track approved changes on main in small reviewed commits.

**Main risks** — template shortcuts can inflate scores, ambiguous checks can alarm families, and free compute can disappear. Use family isolation, clean near-misses, abstention, a timed pilot and a runnable fallback. Restrict any LLM to optional item matching or wording. Deterministic code owns dates, amounts and presence. Avoid exposing real documents to public infrastructure.

**Codex use and evidence** — use the PDF skill for multipage rendering checks and computer-use skill for browser walkthroughs when those tasks begin. Create a reusable audit skill only if the procedure repeats. Review generator and scorer independently for shared assumptions, inspect training diffs for frozen layers and review privacy before publishing. After approval, automate quick synthetic CI on changes and consider a scheduled evidence-gap check. Keep training, locked evaluation and publishing manual. Index evidence by the supplied rubric, prioritising lifecycle depth, capability fit and model choices, with a working live application and original planted-error cases.

## Platform and model selection

Public documentation checked 12 December 2026. These are candidate checkpoint IDs and vendor limits, not measurements. Recheck the exact revision, licence text, processor, dependencies and available accelerator before any approved use. No account capacity, weight compatibility or training feasibility has been tested.

| Candidate and publisher source | Licence on card | Evidence and proposed use |
|---|---|---|
| [Qwen3.5-0.8B](https://huggingface.co/Qwen/Qwen3.5-0.8B) | Apache-2.0 | First choice for instructed image-to-JSON extraction. Card explicitly targets task fine-tuning. Verify full vision, projector and language updates in a pilot. No verified free-GPU recipe. |
| [LFM2.5-VL-450M](https://huggingface.co/LiquidAI/LFM2.5-VL-450M) | [LFM Open License v1.0](https://huggingface.co/LiquidAI/LFM2.5-VL-450M/blob/main/LICENSE) | Smaller memory fallback. Published TRL and Unsloth examples use LoRA. Full tuning unverified. Check eligibility, revenue terms, notices and redistribution conditions before choosing it. |
| [GLM-OCR](https://huggingface.co/zai-org/GLM-OCR) | MIT, separate Apache-2.0 layout dependency in full pipeline | Strongest documentation for full training. [Official example](https://github.com/zai-org/GLM-OCR/blob/main/examples/finetune/README.md) lists at least 24 GB for full SFT. Defer unless allocated hardware fits. |
| [LightOnOCR-2-1B](https://huggingface.co/lightonai/LightOnOCR-2-1B) and [base](https://huggingface.co/lightonai/LightOnOCR-2-1B-base) | Apache-2.0 | Publisher recommends base for adaptation and documents LoRA. Consider transcription plus deterministic parsing if direct JSON fails. Full training budget unknown. |
| [Xiaomi-OCR-0](https://huggingface.co/xiaomi-research/Xiaomi-OCR-0) | Apache-2.0 | OCR and document understanding candidate based on Qwen3.5. [Project](https://github.com/xiaomi-research/Xiaomi-OCR-0) describes pretraining and RL. No downstream full-SFT recipe verified. |

Keep the shortlist small. Benchmark the selected parent and a larger frozen reference, provisionally [Qwen3.5-4B](https://huggingface.co/Qwen/Qwen3.5-4B) (Apache-2.0 on card), if approval and capacity permit. The larger model is an evaluation control only. Do not spend the training window screening every candidate.

### Where work runs

- **Laptop** — CPU rendering and QA, local app and tiny inference probes on the supplied GTX 1650 with 4 GB. Use Python, Pydantic and JSON Schema for shared contracts, seeded HTML/CSS with Playwright for printed pages, Pillow/OpenCV for augmentations, PDFium for rasterisation and pytest for regression fixtures. Record font licences and renderer versions before rendering. Verify dependencies before installation.
- **Kaggle first** — [GPU quota guidance](https://www.kaggle.com/docs/efficient-gpu-usage) describes a weekly reset and typically 30 hours or more depending on supply. [Notebook documentation](https://www.kaggle.com/docs/notebooks) lists 12 hours per GPU session. Check the actual account meter, GPU, VRAM, internet, persistence and remaining time before starting. Use private synthetic-only notebooks. Save resumable checkpoints within approved storage.
- **Colab Free backup** — [FAQ](https://research.google.com/colaboratory/faq.html) gives at most 12 hours and variable GPU availability, idle termination and usage limits. Resume only after rechecking the environment. No automatic paid upgrade.
- **Training** — prefer PyTorch and Transformers with explicit image processing and loss masking. Checkpoint activations, reduce microbatch size and accumulate gradients if needed. Check legibility after any resolution change. Adapters or a frozen vision encoder do not count as full-parameter training.
- **Live application** — deploy a TypeScript web app on [Cloudflare Pages Free](https://developers.cloudflare.com/pages/platform/limits/). Static hosting serves executable assets. Document processing runs on the visitor’s device. Published limits include 25 MiB per asset and 20,000 files per free site. Verify bundle sizes and licences before deployment. Large model weights require a separately approved distribution path. Do not rely on a training notebook as a server.

## Live application acceptance

- **Day 3** — [Desktop smoke test passed](probe.md) using [PDF.js](https://mozilla.github.io/pdf.js/examples/) for native text and rasterisation, then [Tesseract.js](https://github.com/naptha/tesseract.js/) for scanned pages and photos in a worker. Self-host pinned OCR assets. Time first load and measure device memory. Set file, pixel, page and timeout caps based on the probe.
- **Days 9–17** — implement deterministic TypeScript rules shared by browser and offline scorer via schema fixtures. Validate OCR plus field parsers as an independent live fallback. Probe [Transformers.js/WebGPU](https://huggingface.co/docs/transformers.js/main/guides/webgpu) support for the selected VLM, including processor, export, quantisation, memory and browser compatibility. Rescore exported predictions. A training win alone does not qualify a browser engine. If VLM delivery fails, keep its results separate and label the running OCR engine accurately.
- **Days 18–22** — process pages sequentially, show progress and cancellation, validate extracted JSON, and link each issue to the original page. Avoid analytics, persistent document storage and remote OCR. Inspect network traffic for document content and metadata. Clear worker memory, previews and object URLs on reset. Ask judges to use fictional files. Never reuse uploads for research.
- **Day 24** — in fresh desktop and mobile sessions without a developer machine running, open the public URL. Supply a newly generated mixed claim, including a multipage PDF and phone image. Confirm the clean result, then change a printed total and omit a referenced report. Verify the changed result, both evidence links and inventory. Test unclear input, unsupported files, reset, cold-load latency and the non-WebGPU path. Require the agreed timing budget and no file transmission. Save a sanitised test report with engine and build ID. Cached predictions, local-only builds and prerecorded results fail this gate. Repeat before submission.

## Evaluation data research

**Starting point on 12 December** — no consented redacted documents available. This search did not establish a permissioned Indian hospital claim image collection matching the task. Keep real-world accuracy unverified.

| Source reviewed | Decision |
|---|---|
| [NRCeS ABDM FHIR examples](https://nrces.in/ndhm/fhir/r4/6.5.0/all-examples.html) | Check Indian record types and field relationships during design. Structured examples cannot validate document-image extraction. Do not copy people, IDs or pages. |
| [ClinOCR-Bench](https://github.com/ClinOCR-Bench/ClinOCR-Bench) | Possible independent synthetic OCR stress test. Repository lists MIT. Verify data-specific rights, language, provenance, overlap and labels before any approved download. Keep separate from claim metrics. |
| [PhysioNet MIMIC-IV-Note](https://physionet.org/content/mimic-iv-note/2.2/) | Exclude. Deidentified clinical text cannot evaluate Indian page layouts, photos or linked claim folders. |

**Day 3** — defined a [source register](baseline.md#source-register) with owner, licence, consent scope, geography, format, labels, permitted uses, retention and deletion. Consider blank forms or independently created fictional examples from willing practitioners only after permission. No outreach without approval. Do not scrape patient uploads or use employer material.

**Day 8** — screen candidates and record accept or reject reasons. If no qualifying material exists, use independently designed held-out fictional layouts and physical print-and-phone recaptures where feasible. Keep every recapture with its parent split. Seal evaluation examples and exclude their template families from tuning.

**Day 25** — if real records later become available, require documented permission for private evaluation, redaction before receipt and review for hidden text, metadata, barcodes, faces and identifiers. Reject uncertain records. Keep approved files encrypted offline outside Git and cloud notebooks, annotate independently, restrict access and delete on the agreed date. Never train on or publish them. Report separate non-identifying aggregate findings only when permitted. Otherwise label the evidence synthetic-only and document the remaining generalisation gap.

### Day 3 follow-up · 14 December 2026

Completed [visual comparison](../app/probe/index.html). Select **Run again** for fresh synthetic samples, **Show full pages** for uncropped previews and **Technical results** for timing details.

Completed the [hospital scan stress test](probe.md) on 14 December. Keep the demo family outside evaluation. Check preprocessing on independent validation layouts during the browser comparison.

Completed the [local quantised Qwen comparison](probe.md#d3-vision--local-comparison-procedure) on 14 December. Formal baseline, VLM browser export and latency gates remain open.
