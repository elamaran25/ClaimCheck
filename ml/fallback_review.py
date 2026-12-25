"""Read-only analysis of the fixed Day 12 validation decision."""
from collections import Counter
import json

from ml import fallback, parent, scoring

REPORT = "2e20341589eda8a7bbe65e57cff5c8ff1ffeba649f9bb6333d8e8588a878e08f"


def review():
    if parent.digest(fallback.OUT / "report.json") != REPORT:
        raise ValueError("Unexpected fallback report")
    fallback.run("replay")
    report = json.loads((fallback.OUT / "report.json").read_bytes())
    counts = report["scores"]["routed"]
    print("Accuracy %.2f%%, recall %.2f%%" % (counts["accuracy"]*100, counts["recall"]*100))
    claims = json.loads((fallback.OUT / "claims.json").read_bytes())["routed"]
    pages = json.loads((fallback.OUT / "pages.json").read_bytes())
    stats = Counter()
    for record in parent.validation():
        family = record["family"]
        gold = record["claim"]
        claim = claims[gold["claim_id"]]
        stats[family,"claims"] += 1
        stats[family,"row_reviews"] += claim["counts"]["row_reviews"]
        if claim["counts"]["row_reviews"]:
            short = False
            for page in gold["pages"]:
                if page["extraction"]["type"] == "bill":
                    view = record["images"][page["page_id"]]
                    obj = json.loads(pages["bill-" + view["sha256"]]["raw"])
                    short |= len(obj["items"]) < len(page["extraction"]["items"])
            stats[family,"reviewed with fewer parsed rows"] += short
        actual = Counter(map(scoring.signature, claim["findings"]))
        missed = Counter(map(scoring.signature, record["expected"])) - actual
        for rule, target, _, _ in missed:
            if rule != "please_verify":
                stats[family,"missed",rule,target if rule=="bill_sum" else "other"] += 1
    print(stats)


if __name__ == "__main__":
    review()
