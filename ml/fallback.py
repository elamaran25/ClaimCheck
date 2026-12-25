"""Offline OCR fallback comparison using original images and saved transcripts."""
import argparse
import base64
from hashlib import sha256
from collections import Counter
from difflib import SequenceMatcher
import json
from pathlib import Path
import subprocess

import cv2
import numpy as np

from data.generate import encode
from data.seal import freeze
from ml import browser, ocr_report, ocr_review, parent
from ml.checks import check, normalize
from ml.contracts import Claim
from ml.scoring import score_findings, score_pages, ratio

OUT = Path("runs/ocr-v2-final")


def close_readings(values):
    # Similarity only requests review. It cannot establish a match.
    unique = sorted({normalize(v) for v in values})
    return len(unique) > 1 and all(
        SequenceMatcher(None, a, b, autojunk=False).ratio() >= .75
        for i, a in enumerate(unique) for b in unique[i+1:])


def guarded(claim, rows):
    """Apply only to OCR for a confirmed encounter and complete source inventory."""
    findings = check(claim, encounter=True, complete=True, additive=True)
    bills = [p for p in claim.pages if p.extraction.type == "bill"]
    incomplete = [p for p in bills if not rows.get(p.page_id)
                  or rows[p.page_id] != len(p.extraction.items)]
    reports = [p for p in claim.pages if p.extraction.type == "report"]
    for finding in findings:
        rule, target = finding["rule"], finding["target"]
        if rule == "identity":
            readings = [getattr(p.extraction, target).value for p in claim.pages
                        if p.extraction.type != "unknown" and getattr(p.extraction, target).state == "read"]
            if close_readings(readings):
                finding["rule"] = "please_verify"
        if rule == "missing_paper" and reports:
            # An unmatched report may be the referenced paper with OCR damage.
            finding["rule"] = "please_verify"
            finding["evidence"].extend(dict(page_id=p.page_id, path="report_id") for p in reports)
    if incomplete:
        findings = [f for f in findings if (f["rule"], f["target"]) != ("bill_sum", "subtotal")]
        findings.append(dict(rule="please_verify", target="invoice_rows", inventory=[],
                             evidence=[dict(page_id=p.page_id, path="items") for p in incomplete]))
    return findings


def reparse(jobs, source):
    rows = ocr_report.read_results(jobs, source)
    requests = []
    for key, (pid, kind, name) in jobs.items():
        data = (parent.SOURCE / name).read_bytes()
        if sha256(data).hexdigest() != rows[key]["sha"]:
            raise ValueError("Changed image")
        request = dict(type=kind, text=rows[key]["text"])
        if kind == "bill":
            pixels = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_GRAYSCALE)
            request.update(pixels=base64.b64encode(pixels).decode(), width=pixels.shape[1])
        requests.append(encode(request))
    raw = subprocess.check_output(["node", "app/probe/reparse.mjs"], input=b"".join(requests))
    for row, line in zip(rows.values(), raw.splitlines(), strict=True):
        parsed = json.loads(line)
        if row["error"]:
            parsed["raw"] = row["raw"]
        row.update(parsed)
    return rows


def evaluate(records, lookup, results, mode):
    total, details = Counter(), {}
    for record in records:
        gold = Claim.model_validate_json(encode(record["claim"]))
        sources = {p.page_id: results[lookup[mode, p.page_id]] for p in gold.pages}
        pages = []
        counts = score_pages(gold, {pid: r["raw"] for pid, r in sources.items()},
                             record["family"], "clean", predicted_pages=pages)
        findings = guarded(gold.model_copy(update={"pages": pages}),
                           {pid: r["rows"] for pid, r in sources.items()})
        counts.update(score_findings(record["expected"], findings))
        counts["row_reviews"] = sum(f["target"] == "invoice_rows" for f in findings)
        details[gold.claim_id] = dict(counts=counts, findings=findings,
                                      sources={pid: r["id"] for pid, r in sources.items()})
        total.update(counts)
    return details, dict(total, accuracy=ratio(total,"all/hits","all/eligible"),
                         recall=ratio(total,"matched","planted"),
                         false_alarm_rate=ratio(total,"false_alarms","clean"))


def run(mode):
    train = mode == "practice"
    source = Path("runs/ocr-train-final") if train else browser.RUN
    paths = [Path(__file__), Path("ml/scoring.py"), Path("ml/checks.py"), Path("ml/ocr_report.py"),
             *(browser.APP / name for name in ("extract.mjs", "fallback.mjs", "reparse.mjs"))]
    settings = dict(code={p.name:parent.digest(p) for p in paths}, previous=ocr_review.DIGEST,
                    seal=parent.SEAL_HASH, node=subprocess.check_output(["node","-v"],text=True).strip(),
                    cv2=cv2.__version__)
    records = browser.training() if train else parent.validation()
    jobs, lookup = parent.requests(records)
    if mode == "replay" and (OUT / "settings.json").read_bytes() != encode(settings):
        raise ValueError("Configuration changed")
    if not train:
        if parent.digest(source / "report.json") != ocr_review.DIGEST:
            raise ValueError("Wrong Day 11 report")
        frozen = json.loads((source / "report.json").read_bytes())
        if frozen["sources"].keys() != jobs.keys():
            raise ValueError("Unexpected request inventory")
        for key, digest in frozen["sources"].items():
            pid = jobs[key][0]
            if parent.digest(source / (pid + ".json")) != digest:
                raise ValueError("Changed transcript")
    if mode == "validate":
        OUT.mkdir(parents=True, exist_ok=False)
        freeze(OUT / "settings.json", encode(settings))
    results = reparse(jobs, source)
    scores, details = {}, {}
    for route in ("routed", "gold_type"):
        details[route], scores[route] = evaluate(records, lookup, results, route)
    if not train:
        old = json.loads((source / "claims.json").read_bytes())["routed"]
        delta = ocr_report.paired(records, details["routed"], old)
        freeze(OUT / "pages.json", encode(results))
        freeze(OUT / "claims.json", encode(details))
        print("Paired", delta)
        print("Report", freeze(OUT / "report.json", encode(dict(scores=scores, paired=delta))))
    print("Routes agree", scores["routed"] == scores["gold_type"])
    print({k:v for k,v in scores["routed"].items() if not k.startswith("field/")})
    for key in ("patient_name","encounter_id","report_id","invoice_id","total"):
        print(key, *(scores["routed"]["field/"+key+"/"+metric] for metric in ("hits","eligible")))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["practice", "validate", "replay"])
    run(parser.parse_args().mode)
