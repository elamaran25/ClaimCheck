# Day 12 · Full-model pilot decision · 23 December 2026

**Hold the local full-model AdamW pilot.** The GPU cannot hold the training state, and currently free host RAM cannot hold the standard optimizer states alone. No model was instantiated. No training, inference, checkpoint save, cloud access or spending took place. This is a feasibility estimate. The timed pilot acceptance check is still open.

## Local evidence

The local planning script `runs/day12_budget.py` read the pinned safetensors header, matched names against the index and checked the [original parent](parent-v1.md) settings and report digests. Both matched. The script stays outside Git with local run files. The holdout was not accessed.

The checkpoint stores 873,438,784 scalar elements. The installed Transformers Qwen3.5 implementation ties the output head to input embeddings and lists unexpected MTP weights under ignored load keys. Excluding 20,452,864 MTP elements and counting the tied embedding once gives a working estimate of 852,985,920 elements. Language accounts for 752,393,024, vision excluding the merger for 88,004,352 and the merger for 12,588,544. These are header-derived estimates. Verify actual unique parameters, buffers, missing and unused keys against the loaded architecture before any update.

GTX 1650 reported 4,096 MiB total and 3,938 MiB free. Windows reported 15,724 MiB total and 4,877 MiB free host RAM. The working volume had 570.59 GiB free. Free memory is a snapshot.

| Assumed persistent state | Bytes per element | Estimated GiB |
|---|---:|---:|
| Half-precision weights | 2 | 1.589 |
| Half weights and matching gradients | 4 | 3.178 |
| Half weights, gradients and both half moments | 8 | 6.355 |
| Half weights and gradients with both FP32 moments | 12 | 9.533 |
| FP32 weights, gradients and both FP32 moments | 16 | 12.710 |
| FP32 state above plus a full half-weight copy | 18 | 14.299 |

Multiply the estimated unique element count by bytes per element and divide by 2^30. Rows are alternative accounting scenarios. Half moments illustrate a lower bound, with no numerical stability claim. The proposed reference uses FP32 parameters and AdamW state with autocast where supported. No extra master copy is assumed for FP32 parameters.

These figures omit activations, attention buffers, temporary optimizer allocations, image processing, runtime and allocator overhead. For scale, a single dense FP32 logits tensor at 2,048 positions would add 1.895 GiB. Actual lengths and loss implementation matter. Two FP32 checkpoint payloads with both moments but no gradients need roughly 19.066 GiB before metadata and temporary writes. Disk is ample for these payloads. Reducing the microbatch, checkpointing activations or reducing image size cannot remove the persistent state floor.

## Options and decision

- Local GPU with standard full AdamW cannot fit. CPU-only execution and conventional CPU offload lack sufficient free RAM at inspection. Disk offload, factored optimizers and reduced-state methods are unbenchmarked. No runtime or cost claim is possible for them.
- Prefer an adequately provisioned local accelerator for any later approved pilot. A 24 GiB class device is a planning target, with no guarantee of fit. Check actual free memory, supported precision and peak allocation before committing to a run. No remote capacity is assumed.
- Keep the [browser fallback](browser-v1.md) available for development. Prioritise train-fixture checks for missed invoice rows and ambiguous IDs if full updates remain infeasible. Adapters, a frozen encoder or a smaller replacement would change the experiment. A replacement parent requires its own untouched baseline.

## Execution protocol after separate approval

1. **Preflight.** Freeze code, parent revision, processor, prompt, resolution, seed, precision, optimizer, learning rate, accumulation, clipping policy, evaluation schedule and output path before executing. Require a separate empty pilot directory. Reconfirm baseline hashes. Leave the held-out archive sealed. Use only the [clean training split](clean-v1.md), deduplicate identical image and type pairs and exclude camera variants. Keep validation outside updates.
2. **Data rehearsal.** Choose a short report, a dense invoice and continuation examples by training metadata. Use the original parent prompt and image settings. Serialize only the extraction object as the answer. Mask system, instruction, image and padding tokens from loss. Check answer-token alignment, round-trip schema validity and the longest target against the context budget. Reject truncation and label leakage. A revised prompt requires a separate comparison.
3. **Memory and update proof.** Begin with a single page per microbatch and activation checkpointing. Inventory unique parameters, require optimizer coverage and check training flags for language, vision and merger. Record synchronized allocated and reserved peaks at load, forward, backward and the first optimizer step, when lazy moments appear. Separate warm-up from repeated short and dense timings. Log loss, finite gradients, skipped updates and actual parameter deltas per component. Verify gradient-driven changes independently of weight decay. Investigate missing gradients and unchanged components before continuing.
4. **Resume proof.** Save model, optimizer, scheduler, scaler if used, random states, sampler position, preprocessing settings and step. Reload in a fresh process. Compare the next batch IDs, loss and parameter changes with an uninterrupted control under a predeclared precision tolerance. Retain the last verified checkpoint until its successor passes.
5. **Budget decision.** Compute planned optimizer steps from deduplicated train size, epochs, microbatch, accumulation and final partial-batch policy. Project total time from measured page-mix step times plus startup, evaluation, checkpoint writes and a measured restart with replay of work since the last checkpoint. Compare with the actual approved time and storage available. Inference timing cannot substitute for step timing.

**Stop** on an incompatible architecture, data mismatch, out-of-memory event, non-finite gradient, missing module updates, resume divergence or insufficient recovery budget. Record the failure and preserve the parent. No automatic full run. A successful pilot establishes execution feasibility only. Selection still requires the [Gate C criteria](baseline.md), including the false-alarm constraint.

**Done for planning** when the memory model, local decision, execution checks and fallback are recorded. **Done for the pilot** only after measured peaks, timings, update evidence, resume results and a feasible full-run projection are reviewed.

## 2026-12-25 · Day 12 · Offline preflight

The local script `runs/day12_preflight.py` checked the installed architecture on PyTorch's meta device. The tied head shared its embedding parameter. Every named parameter matched the pinned checkpoint shape and all remaining tensor names were MTP entries. All 852,985,920 unique parameter elements had gradients enabled by default. That confirms the count without establishing that gradients flow or weights update.

The original processor and prompts were applied on CPU to the clean training split. Image hashes matched and repeated images had consistent labels. Compact JSON targets round-tripped exactly. Lengths include a planned end token. Combined lengths include the image and prompt prefix.

| Train type | Distinct images | Target token range | Longest combined sequence |
|---|---:|---:|---:|
| Bill | 34 | 372–578 | 1,346 |
| Prescription | 26 | 202–214 | 974 |
| Discharge summary | 24 | 197–215 | 974 |
| Report | 24 | 211–229 | 979 |

None of the 108 targets exceeded the 1,024-token generation cap. At the longest observed length, a full FP32 logits tensor would occupy 1.245 GiB. This is an allocation estimate. Actual loss masking, measured peak memory, timing and checkpoint recovery remain untested. The baseline settings and report hashes matched the pinned values. No model weights were loaded or forward pass executed.
