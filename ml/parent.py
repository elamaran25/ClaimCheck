"""Offline, resumable validation-only parent run. No updates or remote code."""
from collections import Counter
import hashlib
from importlib.metadata import distributions
import json
import os
from pathlib import Path
import platform
from time import perf_counter

from data.generate import encode
from data.seal import SEAL, SOURCE, freeze
from ml.contracts import Claim
from ml.scoring import decode, ratio, score_claim

REV = "2fc06364715b967f1860aea9cf38778875588b17"
MODEL = Path("checkpoints") / REV
WEIGHT = "model.safetensors-00001-of-00001.safetensors"
HASH = "04b1c301231dd422b8860db31311ab2721511346a32cb1e079c4c4e5f1fe4696"
SEAL_HASH = "3e7b379e9ac48e5b4730529bb764414763ebeaae0249547acb04c66dbe1cbab0"
OUT = Path("runs/parent-v1")
BATCH = 4
SIZE = (640, 896)
LIMIT = 1024
FIELDS = {
    "bill": "invoice_id invoice_date service_start service_end items subtotal discount tax total. "
            "items is an array of objects with description quantity unit_price amount",
    "report": "report_id test_name collected_on reported_on",
    "prescription": "prescribed_on prescriber medicines. medicines is an array of objects "
                    "with name strength quantity",
    "discharge_summary": "admitted_on discharged_on references. references is an array of printed report IDs",
}


def prompt(kind):
    return (
        f'Read this {kind} page. Return ONLY one JSON object, no markdown. '
        f'Start with "type":"{kind}" and "continuation":"first" or "continued" or "unknown". '
        'Include every key: patient_name encounter_id hospital ' + FIELDS[kind] + '. '
        'Every other scalar including row cells and reference IDs must be an object '
        '{"state":"read","raw":"printed text","value":"normalized text"}. '
        'Use YYYY-MM-DD dates, decimal strings for quantity and integer paise for all money '
        '(12.34 INR becomes 1234). Preserve identifiers and leading zeros. '
        'For missing or obscured fields use {"state":"absent","raw":null,"value":null} '
        'or {"state":"unreadable","raw":null,"value":null}. '
        'Keep rows in printed order. Empty arrays if no rows. Never infer, correct or calculate values.'
    )


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def validation(root=SEAL):
    if digest(root / "manifest.json") != SEAL_HASH:
        raise ValueError("Unrecognized development seal")
    index = json.loads((root / "manifest.json").read_bytes())
    path = root / "validation.json"
    if digest(path) != index["hashes"]["validation"]:
        raise ValueError("Changed validation split")
    records = json.loads(path.read_bytes())
    for record in records:
        for view in record["images"].values():
            if (not view["path"].startswith("validation/")
                    or digest(SOURCE / view["path"]) != view["sha256"]):
                raise ValueError("Invalid validation image")
    return records


def requests(records):
    jobs, lookup = {}, {}
    for record in records:
        for page in record["claim"]["pages"]:
            pid = page["page_id"]
            view = record["images"][pid]
            for mode, kind in (("routed", view["route"]), ("gold_type", page["extraction"]["type"])):
                key = kind + "-" + view["sha256"]
                lookup[mode, pid] = key
                jobs.setdefault(key, (pid, kind, view["path"]))
    return jobs, lookup


def summarize(records, lookup, answers):
    reports, details = {}, {}
    for mode in ("routed", "gold_type"):
        total = Counter()
        details[mode] = {}
        for record in records:
            claim = Claim.model_validate_json(encode(record["claim"]))
            outputs, pages = {}, {}
            for page in claim.pages:
                pid = page.page_id
                key = lookup[mode, pid]
                result = answers[key]
                outputs[pid] = result["raw"]
                pages[pid] = dict(key=key, status=decode(page, outputs[pid])[0],
                                  source_page=result["pid"], batch_seconds=result["seconds"])
            counts, findings = score_claim(claim, outputs, record["expected"], record["family"],
                                            "clean", encounter=True, complete=True, additive=True)
            total.update(counts)
            details[mode][claim.claim_id] = dict(pages=pages, counts=counts, findings=findings)
        reports[mode] = dict(total, accuracy=ratio(total, "all/hits", "all/eligible"),
                             recall=ratio(total, "matched", "planted"),
                             false_alarm_rate=ratio(total, "false_alarms", "clean"))
    return reports, details


def run():
    os.environ["HF_HUB_OFFLINE"] = "1"
    import torch
    from PIL import Image
    from transformers import AutoProcessor, AutoModelForImageTextToText

    records = validation()
    jobs, lookup = requests(records)
    files = {p.name: digest(p) for p in MODEL.iterdir() if p.is_file()}
    if files.get(WEIGHT) != HASH or files.get("tokenizer.json") != (
            "5f9e4d4901a92b997e463c1f46055088b6cca5ca61a6522d1b9f64c4bb81cb42"):
        raise ValueError("Publisher hash mismatch")
    torch.manual_seed(20261215)
    config = dict(model="Qwen/Qwen3.5-0.8B", revision=REV, files=files, seal=SEAL_HASH,
                  scorer="edad2a7d99d8374753d98dc4590968eb24bc49ec",
                  code={name: digest(Path(name)) for name in
                        ("ml/parent.py", "ml/checks.py", "ml/scoring.py", "ml/contracts.py")},
                  prompts={k: prompt(k) for k in FIELDS}, seed=20261215,
                  device=torch.cuda.get_device_name(), cuda=torch.version.cuda,
                  python=platform.python_version(), platform=platform.platform(),
                  packages={d.name: d.version for d in distributions()},
                  size=SIZE, batch=BATCH, limit=LIMIT, dtype="float16", greedy=True, thinking=False)
    start = perf_counter()
    processor = AutoProcessor.from_pretrained(MODEL, local_files_only=True)
    processor.tokenizer.padding_side = "left"
    model = AutoModelForImageTextToText.from_pretrained(
        MODEL, dtype=torch.float16, local_files_only=True, attn_implementation="sdpa").eval().to("cuda")
    torch.cuda.synchronize()
    load_seconds = perf_counter() - start
    run_id = freeze(OUT / "settings.json", encode(config))
    print("Loaded", run_id, load_seconds, flush=True)
    answers = {}
    seconds = 0
    keys = sorted(jobs)
    with torch.inference_mode():
        for offset in range(0, len(keys), BATCH):
            batch = keys[offset:offset+BATCH]
            path = OUT / f"batch-{offset}.json"
            if not path.exists():
                start = perf_counter()
                texts, images = [], []
                for key in batch:
                    pid, kind, name = jobs[key]
                    images.append(Image.open(SOURCE / name).convert("RGB").resize(SIZE, Image.Resampling.LANCZOS))
                    chat = [dict(role="user", content=[dict(type="image"), dict(type="text", text=prompt(kind))])]
                    texts.append(processor.apply_chat_template(chat, tokenize=False,
                                                               add_generation_prompt=True, enable_thinking=False))
                inputs = processor(text=texts, images=images, padding=True, return_tensors="pt").to("cuda")
                tokens = model.generate(**inputs, max_new_tokens=LIMIT, do_sample=False, num_beams=1)
                output = tokens[:, inputs.input_ids.shape[1]:].cpu()
                raw = processor.batch_decode(output, skip_special_tokens=True, clean_up_tokenization_spaces=False)
                elapsed = perf_counter() - start
                rows = {key: dict(pid=jobs[key][0], raw=raw[i], seconds=elapsed,
                                  tokens=output[i].tolist(), text=texts[i]) for i, key in enumerate(batch)}
                freeze(path, encode(dict(run=run_id, rows=rows, load_seconds=load_seconds)))
            checkpoint = json.loads(path.read_bytes())
            if checkpoint["run"] != run_id or sorted(checkpoint["rows"]) != batch:
                raise ValueError("Incompatible checkpoint")
            answers.update(checkpoint["rows"])
            seconds += answers[batch[0]]["seconds"]
            print(len(answers), "/", len(keys), "batch seconds", answers[batch[0]]["seconds"], flush=True)
    reports, details = summarize(records, lookup, answers)
    freeze(OUT / "claims.json", encode(details))
    print("Report", freeze(OUT / "report.json", encode(dict(scores=reports, seconds=seconds))))
    print("Total batch seconds", seconds, "requests", len(answers))
    for mode, counts in reports.items():
        print(mode, {k: v for k, v in counts.items() if "/" not in k or k.startswith(("all/", "status/"))})


if __name__ == "__main__":
    run()
