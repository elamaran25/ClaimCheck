"""Score exported browser decisions without substituting Python findings."""
import argparse
from collections import Counter, defaultdict
import json
from math import ceil
from pathlib import Path
from tempfile import TemporaryDirectory

import cv2

from data.generate import encode
from data.seal import freeze
from ml import browser, fallback, ocr_report, parent, review_host, rows, scoring
from ml.contracts import Claim

OUT = Path("runs/browser-v4")
PRACTICE = Path("runs/browser-v4-practice")
REFERENCE = "ec20124f72ac99cd51da40e025792bd65fac325dd0b8ebe98a11628c091c1093"


def read(path):
    return json.loads(path.read_bytes())


def signatures(issues):
    return Counter(map(scoring.signature, issues))


def evaluate(records, outputs, decisions, mode, prior, reference):
    families = defaultdict(Counter)
    details, total = {}, Counter()
    for record in records:
        gold = Claim.model_validate_json(encode(record["claim"]))
        cid = gold.claim_id
        predicted = []
        exported = {p.page_id:outputs[p.page_id][mode] for p in gold.pages}
        counts = scoring.score_pages(gold, {k:json.dumps(v["extraction"]) for k,v in exported.items()},
                                     record["family"],"clean",predicted_pages=predicted)
        decision = decisions[cid][mode]
        issues = decision["issues"]
        counts.update(scoring.score_findings(record["expected"],issues))
        row_map = dict(zip(exported,decision["rows"],strict=True))
        check = fallback.guarded(gold.model_copy(update={"pages":predicted}),row_map)
        counts["rule_drift"] = int(signatures(issues)!=signatures(check))
        counts["changed"] = int(signatures(issues)!=signatures(prior[cid]["findings"]))
        counts["row_reviews"] = sum(f["target"]=="invoice_rows" for f in issues)
        incomplete = False
        for p in gold.pages:
            pid = p.page_id
            r = exported[pid]
            old = reference[pid]
            counts["page_drift"] += int(r["extraction"]!=json.loads(old["raw"]))
            if p.extraction.type=="bill":
                counts["row_drift"] += int(row_map[pid]!=old["rows"])
                amounts = [i["amount"]["value"] for i in r["extraction"].get("items",[])]
                incomplete |= amounts != [i.amount.value for i in p.extraction.items]
        counts["incomplete"] = int(incomplete)
        counts["unreviewed_incomplete"] = int(incomplete and not counts["row_reviews"])
        counts["unsafe_subtotal"] = int(incomplete and any(
            (f["rule"],f["target"])==("bill_sum","subtotal") for f in issues))
        details[cid] = dict(counts=counts, findings=issues)
        families[record["family"]].update(counts)
        total.update(counts)
    return dict(total=total, families=dict(families), paired=ocr_report.paired(records,details,prior))


def reference_run(records, train):
    jobs, lookup = parent.requests(records)
    if train:
        pages = fallback.reparse(jobs,rows.TRAIN)
        rows.inspect(jobs,pages,rows.row_geometry.TRAIN)
        rows.verify_sequence(records,lookup,pages)
        prior = fallback.evaluate(records,lookup,pages,"routed")[0]
    else:
        if parent.digest(rows.OUT/"report.json")!=REFERENCE:
            raise ValueError("Wrong Day 13 report")
        pages = read(rows.OUT/"pages.json")
        prior = read(rows.OUT/"claims.json")["routed"]
    return prior,{pid:pages[key] for (mode,pid),key in lookup.items() if mode=="routed"}


def percentiles(values):
    return [round(sorted(values)[ceil(q*len(values))-1],2) for q in (.5,.95)]


def summarize(records, plan, folder, train):
    session = read(folder/"session.json")
    decisions = session.pop("decisions")
    if set(decisions)!={c["id"] for c in plan["claims"]}:
        raise ValueError("Incomplete decisions")
    outputs, cameras = {}, []
    for job in plan["jobs"]:
        result = read(folder/(job["id"]+".json"))
        if "level" in job:
            live = result["live"]
            cameras.append([job["level"],live["extraction"]["type"],live["reason"],round(result["elapsed"])])
        else:
            outputs[job["id"]] = result
    prior, reference = reference_run(records, train)
    report = dict(session=session, cameras=cameras, unique=len(outputs),
                  pixel_changes=sum(r.get("pixelDifference",False) for r in outputs.values()),
                  pixel_decisions=sum(r.get("pixelDecision",False) for r in outputs.values()),
                  timings={k:percentiles([r[k] for r in outputs.values()])
                           for k in ("decode","ocr","checks","elapsed")})
    print(report)
    expanded = {pid:outputs[key] for pid,key in plan["aliases"].items()}
    for mode in ("replay","fixed","live"):
        result = evaluate(records,expanded,decisions,mode,prior,reference)
        report[mode] = result
        print(mode,{k:v for k,v in result["total"].items() if "/" not in k or
                    k.startswith(("status/","all/","route/"))})
        for family, stats in result["families"].items():
            print(family, *(stats[k] for k in ("all/hits","all/eligible","matched","planted",
                  "false_alarms","clean","prompts","row_reviews")))
        print(result["paired"])
    print("Report",freeze(folder/"report.json",encode(report)))


def run(mode):
    train = mode in ("practice","serve","smoke")
    records = browser.training() if train else parent.validation()
    if mode=="smoke":
        plan,sources = review_host.prepare(records[:2],True)
        with TemporaryDirectory() as tmp:
            review_host.serve(plan,sources,True,Path(tmp))
            session = read(Path(tmp)/"session.json")
            if session["external"] or not session["links"]:
                raise ValueError("Failed browser smoke checks")
            print("Interactive smoke passed",session["links"],"links")
        return
    plan,sources = review_host.prepare(records,train,mode!="serve")
    if mode=="serve":
        return review_host.serve(plan,sources,train,None)
    folder = PRACTICE if train else OUT
    files = [Path(__file__),Path(review_host.__file__),review_host.SCHEMA,Path(fallback.__file__),
             Path(rows.__file__), *(browser.APP/name for name in review_host.FILES)]
    settings = dict(browser=browser.settings(), code={p.name:parent.digest(p) for p in files},
                    cv2=cv2.__version__, reference=REFERENCE, plan=plan)
    if mode!="replay":
        folder.mkdir(exist_ok=False,parents=True)
        freeze(folder/"settings.json",encode(settings))
        review_host.serve(plan,sources,train,folder)
    elif (folder/"settings.json").read_bytes()!=encode(settings):
        raise ValueError("Changed settings")
    freeze(folder/"exports.json",encode({name:parent.digest(folder/(name+".json"))
                                        for name in [*sources,"session"]}))
    summarize(records,plan,folder,train)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode",choices=["practice","validate","serve","replay","smoke"])
    run(parser.parse_args().mode)
