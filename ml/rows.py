"""Paired offline diagnostic. Keep the Day 12 parser and guarded checks intact."""
import argparse
import base64
from collections import Counter, defaultdict
import json
import re
from pathlib import Path
import subprocess

import cv2

from data.generate import encode
from data.seal import freeze
from ml import (browser, fallback, fallback_review, ocr_report, ocr_review,
                parent, row_geometry, scoring)

OUT = Path("runs/ocr-v3")
TRAIN = Path("runs/ocr-train-final")


def inspect(jobs, results, folder):
    bills = {k: j for k, j in jobs.items() if j[1] == "bill"}
    boxes = ocr_report.read_results(bills, folder)
    requests = []
    for key, (pid, _, name) in bills.items():
        row = results[key]
        geom = boxes[key]
        path = parent.SOURCE / name
        if row["id"] != pid or row["sha"] != parent.digest(path):
            raise ValueError("Wrong page")
        gray = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
        tsv = geom.get("tsv") if not geom["error"] and geom["text"] == row["text"] else None
        requests.append(encode(dict(raw=row["raw"], text=row["text"], tsv=tsv,
                                    width=gray.shape[1], pixels=base64.b64encode(gray).decode())))
    raw = subprocess.check_output(["node", "app/probe/row-review.mjs"], input=b"".join(requests))
    for key, line in zip(bills, raw.splitlines(), strict=True):
        results[key].update(json.loads(line))
    print(Counter(results[k]["reason"] for k in bills))


def practice():
    records = browser.training()
    jobs, lookup = parent.requests(records)
    results = fallback.reparse(jobs, TRAIN)
    inspect(jobs, results, row_geometry.TRAIN)
    verify_sequence(records, lookup, results)
    if any(not results[k]["rows"] for k in jobs if k.startswith("bill-")):
        raise ValueError("Training alignment failed")
    _, scores = fallback.evaluate(records, lookup, results, "routed")
    print({k:v for k,v in scores.items() if "/" not in k})


def verify_sequence(records, lookup, results):
    # Check printed pagination against the supplied file inventory.
    for record in records:
        files = defaultdict(list)
        for page in record["claim"]["pages"]:
            files[page["file_id"]].append(page)
        for pages in files.values():
            for page in pages:
                key = lookup["routed", page["page_id"]]
                if not key.startswith("bill-"):
                    continue
                row = results[key]
                numbers = re.findall(r"\bPage\s+(\d+)\s+of\s+(\d+)\b", row["text"], re.I)
                if numbers != [(str(page["page_number"]), str(len(pages)))]:
                    row.update(rows=None, reason="uncertain pagination")


def independent(findings):
    return Counter(scoring.signature(f) for f in findings if (f["rule"], f["target"]) not in
                   {("bill_sum", "subtotal"), ("please_verify", "invoice_rows")})


def audit(records, lookup, results, current, old):
    families = defaultdict(Counter)
    changes = {}
    for record in records:
        claim = record["claim"]
        cid = claim["claim_id"]
        now, prior = current[cid], old[cid]
        stats = families[record["family"]]
        for key in ("claims", "clean", "planted", "matched", "false_alarms", "prompts",
                    "row_reviews", "unmatched", "wrong_links", "all/hits", "all/eligible"):
            stats[key] += now["counts"][key]
        if independent(now["findings"]) != independent(prior["findings"]):
            raise ValueError("Unrelated decision changed")
        if now["findings"] != prior["findings"]:
            changes[cid] = dict(before=prior["findings"], after=now["findings"])
        expected, actual, previous = [Counter(map(scoring.signature, findings)) for findings in
                                      (record["expected"], now["findings"], prior["findings"])]
        stats["recovered_subtotals"] += sum(n for k,n in ((expected-previous)&actual).items()
                                            if k[:2] == ("bill_sum","subtotal"))
        complete = True
        for page in claim["pages"]:
            gold = page["extraction"]
            if gold["type"] != "bill":
                continue
            row = results[lookup["routed", page["page_id"]]]
            stats["pages/"+row["reason"]] += 1
            parsed = json.loads(row["raw"]).get("items", [])
            # Stronger diagnostic than the Day 12 count comparison.
            def amounts(items):
                return [item["amount"]["value"] for item in items]
            complete &= amounts(parsed) == amounts(gold["items"])
        category = "complete" if complete else "incomplete"
        stats[category] += 1
        stats[category+"/review"] += now["counts"]["row_reviews"]
        stats[category+"/previous_review"] += prior["counts"]["row_reviews"]
        if not complete:
            stats["unsafe_subtotals"] += sum(k[:2] == ("bill_sum", "subtotal") for k in actual)
    return dict(families), changes


def configuration():
    paths = [Path(__file__), Path("ml/row_geometry.py"), Path("ml/fallback.py"),
             *(browser.APP / n for n in ("rows.mjs","row-review.mjs","fallback.mjs","reparse.mjs"))]
    return dict(browser=browser.settings(), code={p.name:parent.digest(p) for p in paths},
                node=subprocess.check_output(["node","-v"], text=True).strip(), cv2=cv2.__version__,
                previous=fallback_review.REPORT, original=ocr_review.DIGEST)


def compare(replay):
    settings = configuration()
    if replay:
        if (OUT / "settings.json").read_bytes() != encode(settings):
            raise ValueError("Changed settings")
    else:
        OUT.mkdir(parents=True, exist_ok=False)
        freeze(OUT / "settings.json", encode(settings))
    for folder, digest in [(browser.RUN, ocr_review.DIGEST), (fallback.OUT, fallback_review.REPORT)]:
        if parent.digest(folder/"report.json") != digest:
            raise ValueError("Changed comparison")
    records = parent.validation()
    jobs, lookup = parent.requests(records)
    sources = json.loads((browser.RUN/"report.json").read_bytes())["sources"]
    if sources.keys() != jobs.keys():
        raise ValueError("Wrong inventory")
    for k, (pid, _, _) in jobs.items():
        if parent.digest(browser.RUN/(pid+".json")) != sources[k]:
            raise ValueError("Changed transcript")
    boxes = OUT/"boxes"
    if not replay:
        row_geometry.collect(jobs, boxes)
    freeze(OUT/"inputs.json", encode({p.name:parent.digest(p) for p in boxes.glob("*.json")}))
    results = fallback.reparse(jobs, browser.RUN)
    previous = json.loads((fallback.OUT/"pages.json").read_bytes())
    if encode(previous) != encode(results):
        raise ValueError("Changed Day 12 parsing")
    inspect(jobs, results, boxes)
    verify_sequence(records, lookup, results)
    details, scores = {}, {}
    for route in ("routed", "gold_type"):
        details[route], scores[route] = fallback.evaluate(records, lookup, results, route)
    refs = {tag:json.loads((path/"claims.json").read_bytes())["routed"]
            for tag,path in (("day11",browser.RUN),("day12",fallback.OUT))}
    paired = {tag:ocr_report.paired(records, details["routed"], ref) for tag,ref in refs.items()}
    families, changes = audit(records, lookup, results, details["routed"], refs["day12"])
    report = dict(scores=scores, paired=paired, families=families, changed_claims=len(changes))
    for name, value in (("pages",results),("claims",details),("changes",changes),("report",report)):
        print(name, freeze(OUT/(name+".json"), encode(value)))
    print("Routes agree", scores["routed"] == scores["gold_type"])
    print({k:v for k,v in scores["routed"].items() if not k.startswith("field/")})
    print(families, paired, len(changes))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("practice","validate","replay"))
    mode = parser.parse_args().mode
    if mode == "practice":
        practice()
    else:
        compare(mode=="replay")
