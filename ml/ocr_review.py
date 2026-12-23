"""Aggregate frozen errors without exposing IDs or adjusting the parser."""
from collections import Counter
import json

from ml.browser import RUN, compare, parent
from ml.scoring import signature

DIGEST = "fa586768ee6c0776bb5ba27c48d01a3a6bf2ab3d81100db40abbd2fde7852fcd"


def review():
    if parent.digest(RUN / "report.json") != DIGEST:
        raise ValueError("Unexpected browser report")
    compare("replay")
    scores = json.loads((RUN / "report.json").read_bytes())["scores"]
    if scores["routed"] != scores["gold_type"]:
        raise ValueError("Different route results")
    counts = scores["routed"]
    print("Accuracy %.2f%%, false alarms %.2f%%" %
          (counts["accuracy"] * 100, counts["false_alarm_rate"] * 100))
    for path in ("patient_name","encounter_id","invoice_date","service_start","service_end",
                 "admitted_on","discharged_on","prescribed_on","collected_on","reported_on",
                 "total","report_id"):
        print(path, counts[f"field/{path}/hits"], "/", counts[f"field/{path}/eligible"])
    details = json.loads((RUN / "claims.json").read_bytes())["routed"]
    errors = Counter()
    for record in parent.validation():
        claim = record["claim"]
        info = details[claim["claim_id"]]
        expected = Counter(map(signature, record["expected"]))
        for finding in info["findings"]:
            key = signature(finding)
            if expected[key]:
                expected[key] -= 1
                continue
            rule = finding["rule"]
            if rule == "please_verify":
                continue
            group = "clean" if not record["expected"] else "other"
            errors[group, record["family"], rule] += 1
            if rule == "bill_sum":
                for page in claim["pages"]:
                    gold = page["extraction"]
                    if gold["type"] != "bill":
                        continue
                    pid = info["pages"][page["page_id"]]["source_page"]
                    out = json.loads(json.loads((RUN / (pid+".json")).read_bytes())["raw"])
                    if len(out["items"]) < len(gold["items"]):
                        errors[group, "short bill page"] += 1
    print(errors)


if __name__ == "__main__":
    review()
