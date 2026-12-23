"""Build development fixtures. No held-out generation or file inputs."""

import argparse
from collections import Counter
from copy import deepcopy
from datetime import date, timedelta
from hashlib import sha256
import json
from pathlib import Path

from ml.contracts import Claim

VERSION = "truth-dev-v1"
SEED = 20261215
FAMILIES = {
    "train": ("lotus", "cedar"),
    "validation": ("indigo", "saffron"),
    "test": ("reserved-a", "reserved-b"),
}
# Values are field paths relative to a page's extraction object.
DATES = {
    "bill": ("service_start", "service_end"),
    "report": ("collected_on", "reported_on"),
    "discharge_summary": ("admitted_on", "discharged_on"),
}
CASES = ("patient_name", "encounter_id", *DATES, "line_sum", "total",
         "missing_report", "combined", "uncertain", "continuation")


def registry(groups):
    owners = {}
    for split, families in groups.items():
        for family in families:
            if family in owners:
                raise ValueError(f"Repeated family: {family}")
            owners[family] = split
    return owners


def encode(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()


def token(*parts):
    return sha256(encode(parts)).hexdigest()[:20]


def read(value):
    return dict(state="read", raw=value, value=value)


def money(paise):
    return dict(state="read", raw=f"{paise // 100}.{paise % 100:02}", value=paise)


def folder(key, family, continued):
    def number(label, limit):
        return int(token(key, label), 16) % limit

    def day(offset):
        return read((start + timedelta(days=offset)).isoformat())

    start = date(2025, 1, 1) + timedelta(days=number("day", 350))
    tag = key[:10].upper()
    header = dict(patient_name=read(f"Demo {tag}"), encounter_id=read(f"IP-{tag}"),
                  hospital=read(f"Fictional {family.title()} Hospital"), continuation="first")
    lines = []
    subtotal = 0
    for description, count in [("Room", 3), ("Sample test", 1), ("Supplies", 2)]:
        price = 10000 + number(description, 150000)
        subtotal += price * count
        lines.append(dict(description=read(description), quantity=read(str(count)),
                          unit_price=money(price), amount=money(price * count)))
    discount = 1000 + number("discount", 5000)
    tax = 100 + number("tax", 800)
    bill = dict(header, type="bill", invoice_id=read(f"INV-{tag}"), invoice_date=day(3),
                service_start=day(0), service_end=day(3), items=lines,
                subtotal=money(subtotal), discount=money(discount), tax=money(tax),
                total=money(subtotal - discount + tax))
    ref = f"LAB-{tag}"
    pages = [bill]
    if continued:
        pages.append(dict(bill, continuation="continued", items=lines[1:]))
        bill["items"] = lines[:1]
        for field in ("subtotal", "discount", "tax", "total"):
            bill[field] = dict(state="absent", raw=None, value=None)
    pages.extend([
        dict(header, type="prescription", prescribed_on=day(1),
             prescriber=read(f"Dr Demo {family.title()}"),
             medicines=[dict(name=read("DemoTab"), strength=read("5 mg"), quantity=read("2"))]),
        dict(header, type="discharge_summary", admitted_on=day(0), discharged_on=day(3),
             references=[read(ref)]),
        dict(header, type="report", report_id=read(ref), test_name=read("Sample test"),
             collected_on=day(1), reported_on=day(2)),
    ])
    return pages


def source_claim(key, pages):
    sources = []
    for i, page in enumerate(pages):
        sources.append(dict(page_id=token(key, i), file_id=token(key, page["type"]),
                            page_number=2 if page["continuation"] == "continued" else 1,
                            extraction=page))
    claim = dict(version="1.0", claim_id=key, pages=sources)
    Claim.model_validate_json(encode(claim))
    return claim


def pair(seed, family, case, index):
    if registry(FAMILIES).get(family) not in ("train", "validation") or case not in CASES:
        raise ValueError("Expected a development family and known case")
    key = token(VERSION, seed, family, case, index)
    return _make_pair(key, family, case)


def _make_pair(key, family, case):
    """Shared synthetic edits. Callers separately own seed and split selection."""
    pages = folder(key, family, case == "continuation")
    clean = source_claim(token(key, "clean"), pages)
    if case == "continuation":
        return clean, None, []
    changed = deepcopy(pages)
    bill, rx, discharge, report = changed
    edits = []
    if case in ("patient_name", "encounter_id"):
        prefix = "Demo " if case == "patient_name" else "IP-"
        rx[case] = read(prefix + token(key, "other")[:10].upper())
        edits.append(("identity", case, [(i, case) for i in range(len(pages))]))
    elif case in DATES:
        i = next(i for i, page in enumerate(pages) if page["type"] == case)
        first, last = DATES[case]
        changed[i][first], changed[i][last] = changed[i][last], changed[i][first]
        edits.append(("date_order", case, [(i, first), (i, last)]))
    elif case == "line_sum":
        # Change a printed charge and its rate together. Keep both summary equations independent.
        item = bill["items"][1]
        item["amount"] = item["unit_price"] = money(item["amount"]["value"] + 101)
        operands = [(0, f"items[{i}].amount") for i in range(len(bill["items"]))]
        edits.append(("bill_sum", "subtotal", operands + [(0, "subtotal")]))
    elif case == "uncertain":
        bill["total"] = dict(state="unreadable", raw=None, value=None)
        edits.append(("please_verify", "total", [(0, "total")]))
    if case in ("total", "combined"):
        bill["total"] = money(bill["total"]["value"] + 101)
        edits.append(("bill_sum", "total", [(0, f) for f in ("subtotal", "discount", "tax", "total")]))
    if case in ("missing_report", "combined"):
        changed.remove(report)
        edits.append(("missing_paper", discharge["references"][0]["value"], [(2, "references[0]")]))
    altered = source_claim(token(key, "altered"), changed)
    ids = [page["page_id"] for page in altered["pages"]]
    ledger = [dict(rule=rule, target=target,
                   evidence=[dict(page_id=ids[i], path=path) for i, path in paths],
                   inventory=ids if rule == "missing_paper" else [])
              for rule, target, paths in edits]
    return clean, altered, ledger


def build(seed=SEED, repeats=1):
    if repeats < 1:
        raise ValueError("repeats must be positive")
    owners = registry(FAMILIES)
    files, records = {}, []
    coverage = Counter()
    for family, split in owners.items():
        if split == "test":
            continue
        for index in range(repeats):
            for case in CASES:
                clean, altered, ledger = pair(seed, family, case, index)
                for claim, expected in [(clean, []), (altered, ledger)]:
                    if claim is None:
                        continue
                    path = f"{split}/{claim['claim_id']}.json"
                    if path in files:
                        raise ValueError("Duplicate claim")
                    files[path] = encode(claim)
                    coverage.update(p["extraction"]["type"] for p in claim["pages"])
                    coverage.update(e["rule"] for e in expected)
                    records.append(dict(path=path, family=family, split=split, case=case,
                                        clean_id=clean["claim_id"], expected=expected,
                                        sha256=sha256(files[path]).hexdigest()))
    manifest = dict(version=VERSION, seed=seed, repeats=repeats, registry=owners,
                    coverage=coverage, transforms=[], records=records,
                    rights="Original synthetic fixtures. No external data, fonts or models.")
    files["manifest.json"] = encode(manifest)
    return files


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--repeats", type=int, default=1)
    args = parser.parse_args()
    output = build(args.seed, args.repeats)
    digest = sha256(output["manifest.json"]).hexdigest()
    root = Path("data/generated") / VERSION / digest
    for name, content in output.items():
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            if target.read_bytes() != content:
                raise ValueError(f"Existing output differs: {target}")
        else:
            target.write_bytes(content)
    print(root, len(output) - 1, "claims", json.loads(output["manifest.json"])["coverage"])
