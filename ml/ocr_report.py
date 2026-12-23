"""Score the frozen browser run and replay without starting a browser."""
from collections import Counter, defaultdict
import json
from math import ceil
import random
import subprocess

from data.generate import encode
from data.seal import freeze
from ml import parent
from ml.scoring import ratio


def read_results(jobs, folder):
    rows = {}
    for key, (pid, kind, _) in jobs.items():
        row = json.loads((folder / (pid + ".json")).read_bytes())
        if pid != row["id"] or key != kind + "-" + row["sha"]:
            raise ValueError("Wrong source")
        rows[key] = dict(row, pid=pid)
    return rows


def train_report(records, folders):
    jobs, lookup = parent.requests(records)
    for folder in folders:
        rows = read_results(jobs, folder)
        # Only the train command can reparse old training transcripts.
        inputs = [(jobs[k][1], v["text"]) for k, v in rows.items()]
        script = """import {extract} from './app/probe/extract.mjs'
        import fs from 'node:fs'
        console.log(JSON.stringify(JSON.parse(fs.readFileSync(0,'utf8')).map(args=>extract(...args))))"""
        parsed = json.loads(subprocess.check_output(
            ["node", "--input-type=module", "-e", script], input=encode(inputs)))
        for row, result in zip(rows.values(), parsed, strict=True):
            row["raw"] = json.dumps(result)
        counts = parent.summarize(records, lookup, rows)[0]["routed"]
        print(folder, counts["all/hits"], counts["all/eligible"], counts["matched"],
              counts["false_alarms"], counts.get("status/invalid", 0))


def paired(records, current, reference):
    families = defaultdict(lambda: [Counter(), Counter()])
    ids = {r["claim"]["claim_id"] for r in records}
    if ids != current.keys() or ids != reference.keys() or len(ids) != len(records):
        raise ValueError("Incomplete pairing")
    for r in records:
        cid = r["claim"]["claim_id"]
        for target, source in zip(families[r["family"]], [current, reference]):
            target.update(source[cid]["counts"])
    names = sorted(families)
    if len(names) < 2:
        raise ValueError("Insufficient families")
    metrics = {"accuracy": ("all/hits", "all/eligible"), "recall": ("matched", "planted"),
               "false_alarm_rate": ("false_alarms", "clean")}

    def differences(sample):
        pools = [Counter(), Counter()]
        for name in sample:
            for i in range(2):
                pools[i].update(families[name][i])
        result = {}
        for metric, args in metrics.items():
            a, b = [ratio(pool, *args) for pool in pools]
            result[metric] = None if a is None or b is None else a-b
        return result

    rng = random.Random(314159)
    cache = {}
    draws = defaultdict(list)
    for _ in range(10000):
        sample = tuple(sorted(rng.choice(names) for _ in names))
        if sample not in cache:
            cache[sample] = differences(sample)
        for key, value in cache[sample].items():
            draws[key].append(value)
    return {key: dict(delta=value, interval=None if None in draws[key] else
                      [sorted(draws[key])[ceil(q*len(draws[key]))-1] for q in (.025, .975)])
            for key, value in differences(names).items()}


def report(records, folder, config):
    jobs, lookup = parent.requests(records)
    rows = read_results(jobs, folder)
    scores, details = parent.summarize(records, lookup, rows)
    reference = json.loads((parent.OUT / "claims.json").read_bytes())
    times = sorted(r["seconds"] for r in rows.values())
    result = dict(config=config, browser=json.loads((folder / "browser.json").read_bytes()),
                  scores=scores, paired=paired(records, details["routed"], reference["routed"]),
                  unique=len(rows), errors=sum(bool(r["error"]) for r in rows.values()),
                  page_seconds=[times[ceil(q*len(times))-1] for q in (.5, .95)],
                  sources={k: parent.digest(folder / (r["pid"]+".json")) for k,r in rows.items()})
    freeze(folder / "claims.json", encode(details))
    print("Report", freeze(folder / "report.json", encode(result)))
    print({k: v for k,v in result.items() if k not in ("scores","sources")})
    print({k: v for k,v in scores["routed"].items() if not k.startswith("field/")})
