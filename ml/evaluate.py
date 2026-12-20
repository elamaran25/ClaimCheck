"""Development-only oracle and native-text routing checks. No model calls."""
from collections import Counter
from hashlib import sha256
import json

import pypdfium2 as pdfium

from data import generate, render
from ml.checks import check, classify
from ml.contracts import Claim
from ml.scoring import ratio, score_findings, score_pages, signature


def evaluate():
    truth = generate.build()
    printed = render.build()
    manifest = json.loads(printed["manifest.json"])
    if manifest["parent_sha256"] != sha256(truth["manifest.json"]).hexdigest():
        raise ValueError("Unexpected truth parent")
    routes = {}
    for doc in manifest["records"]:
        if doc["split"] not in ("train", "validation"):
            raise ValueError("Outside development inventory")
        with pdfium.PdfDocument(printed[doc["path"]]) as pdf:
            for i, link in enumerate(doc["pages"]):
                text = pdf[i].get_textpage().get_text_bounded()
                routes[link["page_id"]] = classify(text)

    results = {}
    for row in json.loads(truth["manifest.json"])["records"]:
        split = row["split"]
        if split not in ("train", "validation") or row["family"] not in generate.FAMILIES[split]:
            raise ValueError("Unexpected development family")
        claim = Claim.model_validate_json(truth[row["path"]])
        # Run independent rules before reading the expected findings.
        findings = check(claim, encounter=True, complete=True, additive=True)
        expected = row["expected"]
        if Counter(map(signature, findings)) != Counter(map(signature, expected)):
            raise ValueError(f"Ledger mismatch in {claim.claim_id}: {findings}")
        scores = results.setdefault(split, Counter())
        scores.update(score_findings(expected, findings))
        outputs = {}
        for page in claim.pages:
            route = routes.pop(page.page_id)
            scores[f"native/{page.extraction.type}/{route}"] += 1
            scores["native_correct"] += route == page.extraction.type
            outputs[page.page_id] = page.extraction.model_dump_json()
        scores.update(score_pages(claim, outputs, row["family"], "clean"))
    if routes:
        raise ValueError("Extra PDF pages")
    for scores in results.values():
        for metric, num, den in (("oracle_accuracy", "all/hits", "all/eligible"),
                                 ("recall", "matched", "planted"),
                                 ("false_alarm_rate", "false_alarms", "clean"),
                                 ("unmatched_per_claim", "unmatched", "claims"),
                                 ("native_accuracy", "native_correct", "pages")):
            scores[metric] = ratio(scores, num, den)
    return results


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, sort_keys=True))
