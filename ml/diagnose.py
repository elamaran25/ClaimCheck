"""Inspect the original parent outputs without changing predictions or scores."""
from collections import Counter, defaultdict
import json

from pydantic import ValidationError

from data.generate import encode
from ml import parent, replay
from ml.contracts import Page
from ml.scoring import unique_keys

SETTINGS = "3dedccc5b527b1f801b5d7384d5c43d0843991652e013f74b21fcc2046be7d7a"
REPORT = "7eac2c51d0ce3bc2ba6e2b48858ea025ba14622d8a14b3283a7da3f6d8af487a"


def inspect_row(kind, row):
    obj = json.loads(row["raw"], object_pairs_hook=unique_keys)
    flags = {"outputs"}
    if parent.prompt(kind) in row["text"]:
        flags.add("prompt_present")
    if len(row["tokens"]) >= parent.LIMIT:
        flags.add("batch_at_limit")
    if obj.get("type") == kind:
        flags.add("type_correct")
    if isinstance(obj.get("patient_name"), str):
        flags.add("plain_patient_name")
    if set(obj) == {"type", "continuation"}:
        flags.add("header_only")
    if {"hospital_invoice_id", "hospital_report_id"} & obj.keys():
        flags.add("merged_id")
    try:
        Page.model_validate_json(encode(dict(page_id="p", file_id="f", page_number=1, extraction=obj)))
    except ValidationError as exc:
        flags.update(error["type"] for error in exc.errors())
    else:
        flags.add("valid")
    return flags


def diagnose():
    replay.replay()
    root = parent.OUT
    if (parent.digest(root / "settings.json") != SETTINGS
            or parent.digest(root / "report.json") != REPORT):
        raise ValueError("Unexpected baseline")
    jobs, _ = parent.requests(parent.validation())
    keys = sorted(jobs)
    grouped = defaultdict(Counter)
    for i in range(0, len(keys), parent.BATCH):
        batch = json.loads((root / f"batch-{i}.json").read_bytes())
        if batch["run"] != SETTINGS or sorted(batch["rows"]) != keys[i:i+parent.BATCH]:
            raise ValueError("Unexpected batch")
        for key, row in batch["rows"].items():
            pid, kind, _ = jobs[key]
            if pid != row["pid"]:
                raise ValueError("Unexpected source")
            flags = inspect_row(kind, row)
            grouped[kind].update(flags)
            grouped["all"].update(flags)
    return grouped


if __name__ == "__main__":
    print(json.dumps(diagnose(), sort_keys=True))
