# Untouched parent validation · 21 December 2026

**Gate B was open on 21 December.** See the [23 December seal and diagnosis](holdout-v1.md). The [clean development splits](clean-v1.md) are frozen and the local baseline is complete. The repository has reserved family placeholders. An independent held-out content seal could not be verified. No test content was accessed or created. No training, cloud compute or paid service was used.

## Outcome

The [native heading router](evaluation-dev.md) agreed with the supplied type on every validation page. The routed and gold-type paths therefore used identical requests and scored identically. Only clean page pixels and a type-specific instruction reached the model. This is a native PDF routing plus image extraction baseline. Camera and image-only routing performance remain unmeasured.

| Validation measure | Both paths |
|---|---:|
| Invalid extractions / pages | 166 / 166 |
| Exact field hits / eligible | 0 / 1,832 |
| Indigo and Saffron, each | 0 / 916 |
| Bill | 0 / 978 |
| Prescription | 0 / 336 |
| Discharge summary | 0 / 252 |
| Report | 0 / 266 |
| Fixes matched / planted | 0 / 20 |
| False alarms / clean claims | 0 / 22 |
| Verification prompts / claims | 42 / 42 |
| Unmatched fixes and wrong links | 0 each |

All 108 unique outputs parsed as JSON objects. In 97, patient_name was a plain string. The contract requires a field object with state, raw and value. Other observed issues included a merged key and decimal currency amounts. Under the [frozen protocol](baseline.md), invalid extractions lose every eligible field. This score cannot measure how much text was legible. The absence of false alarms reflects abstention. No repairs, prompt changes or second attempts were used. Any revised interface needs a separate decision and fresh comparison.

## Run record

- [Qwen/Qwen3.5-0.8B revision](https://huggingface.co/Qwen/Qwen3.5-0.8B/tree/2fc06364715b967f1860aea9cf38778875588b17), [Apache 2.0 licence](https://huggingface.co/Qwen/Qwen3.5-0.8B/blob/2fc06364715b967f1860aea9cf38778875588b17/LICENSE). Verified local files against publisher Git blob IDs or LFS digests. Original weights, FP16 evaluation, no quantisation or updates.
- Windows, Python 3.12.10, NVIDIA GeForce GTX 1650, CUDA 12.6, [runtime pins](../requirements-parent.txt). Reference PyTorch kernels handled causal convolution and gated delta operations.
- Seed 20261215, RGB Lanczos 640 × 896, publisher processor and chat template, thinking disabled, greedy decoding, 1,024 new tokens maximum. See [exact prompts and runner](../ml/parent.py). Settings SHA-256 `3dedccc5b527b1f801b5d7384d5c43d0843991652e013f74b21fcc2046be7d7a`.
- One generation per distinct image digest and type. Preserve every source page in scoring. The 108 requests ran in 27 batches of 4. Total batch wall time was 1,058.4394376 seconds. Median 31.985113900000215 seconds and p95 55.22229909999987 seconds per batch. These shared response times include image preparation through decoding. They exclude model loading and do not establish individual page latency or browser timing.
- Report SHA-256 `7eac2c51d0ce3bc2ba6e2b48858ea025ba14622d8a14b3283a7da3f6d8af487a`. Offline replay reproduced the claim details and report byte for byte. Regeneration on another machine remains unverified.

## Local reproduction

Rebuild the clean snapshot first. Use an isolated environment with the pinned CUDA wheels from the PyTorch cu126 index and remaining dependencies from PyPI. Place the pinned publisher files including the licence, model shard, JSON, text and template files in `checkpoints/<revision>/`. Keep all downloads and outputs outside Git.

```powershell
uv venv runs/parent-env --python 3.12
uv pip install --python runs/parent-env/Scripts/python.exe torch==2.8.0 torchvision==0.23.0 --index-url https://download.pytorch.org/whl/cu126
uv pip install --python runs/parent-env/Scripts/python.exe -r requirements-parent.txt
.\runs\parent-env\Scripts\python.exe -m ml.parent
.\.venv\Scripts\python.exe -m ml.replay
```

Use [replay](../ml/replay.py) alone to verify existing predictions without loading the model. Ignored `runs/parent-v1/` contains settings, batch files with raw text, token IDs and timing, per-claim scores and the aggregate report. Per-page entries identify the generated source and validation status. Resume only with unchanged settings and inputs. Preserve this run before attempting any new experiment.
