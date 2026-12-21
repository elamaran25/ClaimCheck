"""Verify and re-score a completed local run without loading model weights."""
from math import ceil
from collections import Counter
import json
from pathlib import Path

from data.generate import encode
from ml import parent
from ml.scoring import unique_keys


def diagnose(raw):
    """Describe output shape only. Never transform or rescore a prediction."""
    try:
        obj = json.loads(raw, object_pairs_hook=unique_keys)
    except ValueError:
        return "parse failure or repeated key"
    if not isinstance(obj, dict):
        return "non-object"
    if isinstance(obj.get("patient_name"), str):
        return "plain patient_name string"
    return "other object"


def replay():
    root = parent.OUT
    settings = root / "settings.json"
    config = json.loads(settings.read_bytes())
    if config["seal"] != parent.SEAL_HASH or config["revision"] != parent.REV:
        raise ValueError("Wrong snapshot or parent")
    if any(parent.digest(Path(name)) != sha for name, sha in config["code"].items()):
        raise ValueError("Code mismatch")
    records = parent.validation()
    jobs, lookup = parent.requests(records)
    keys = sorted(jobs)
    answers, timings = {}, []
    run_id = parent.digest(settings)
    for start in range(0, len(keys), config["batch"]):
        result = json.loads((root / f"batch-{start}.json").read_bytes())
        batch = keys[start:start + config["batch"]]
        if result["run"] != run_id or sorted(result["rows"]) != batch:
            raise ValueError("Batch mismatch")
        for key, row in result["rows"].items():
            if row["pid"] != jobs[key][0]:
                raise ValueError("Page mismatch")
            answers[key] = row
        timings.append(answers[batch[0]]["seconds"])
    scores, details = parent.summarize(records, lookup, answers)
    report = root / "report.json"
    if (encode(details) != (root / "claims.json").read_bytes()
            or encode(dict(scores=scores, seconds=sum(timings))) != report.read_bytes()):
        raise ValueError("Recomputed report differs")
    print("Settings", run_id, "report", parent.digest(report))
    print("Device", config["device"], "CUDA", config["cuda"], "Python", config["python"])
    print("Unique requests", len(jobs), "batches", len(timings), "seconds", sum(timings))
    print("Batch wall hours", sum(timings) / 3600)
    print("Unique output shapes", Counter(diagnose(row["raw"]) for row in answers.values()))
    print("Batch seconds", {q: sorted(timings)[ceil(q * len(timings)) - 1] for q in (.5, .95)})
    for mode, counts in scores.items():
        print(mode, {k: v for k, v in counts.items()
                     if "/" not in k or k.startswith(("status/", "all/", "family/", "type/"))})


if __name__ == "__main__":
    replay()
