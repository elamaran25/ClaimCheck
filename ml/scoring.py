"""Per-claim scoring against a trusted source inventory and independent ledger."""
from collections import Counter
from decimal import Decimal
import json

from ml.checks import check, normalize
from ml.contracts import Page


def scalars(node, prefix=""):
    if isinstance(node, dict):
        if "state" in node:
            yield prefix, node
        else:
            for key, value in node.items():
                yield from scalars(value, f"{prefix}.{key}" if prefix else key)
    elif isinstance(node, list):
        for i, value in enumerate(node):
            yield from scalars(value, f"{prefix}[{i}]")


def unique_keys(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate JSON key")
    return result


def decode(page, raw):
    if raw is None:
        return "timeout", None
    try:
        extraction = json.loads(raw, object_pairs_hook=unique_keys)
        source = page.model_dump(exclude={"extraction"})
        parsed = Page.model_validate_json(json.dumps(dict(source, extraction=extraction),
                                                     allow_nan=False))
    except (ValueError, TypeError, RecursionError, OverflowError):
        return "invalid", None
    kind = parsed.extraction.type
    if kind == "unknown":
        return "abstention", parsed
    if kind != page.extraction.type:
        return "wrong_type", parsed
    return "valid", parsed


def score_pages(claim, outputs, family, degradation, *, predicted_pages=None):
    """Map page IDs to raw extraction JSON. None denotes a timeout."""
    if outputs.keys() - {p.page_id for p in claim.pages}:
        raise ValueError("Prediction outside source inventory")
    counts = Counter(extra_rows=0, populated_absent=0, populated_uncertain=0,
                     continuation_checked=0, continuation_errors=0)
    for page in claim.pages:
        if page.page_id in outputs:
            status, parsed = decode(page, outputs[page.page_id])
        else:
            status, parsed = "missing", None
        if predicted_pages is not None:
            if parsed is None:
                source = page.model_dump(exclude={"extraction"})
                parsed_page = Page(**source, extraction=dict(type="unknown", reason="uncertain"))
            else:
                parsed_page = parsed
            predicted_pages.append(parsed_page)
        gold = page.extraction.model_dump(mode="json")
        kind = gold["type"]
        route = parsed.extraction.type if parsed else status
        counts["pages"] += 1
        counts[f"status/{status}"] += 1
        counts[f"route/{kind}/{route}"] += 1
        pred = parsed.extraction.model_dump(mode="json") if status == "valid" else {}
        if pred:
            counts["continuation_checked"] += 1
            counts["continuation_errors"] += pred["continuation"] != gold["continuation"]
        for key, rows in pred.items():
            if isinstance(rows, list):
                counts["extra_rows"] += max(0, len(rows) - len(gold[key]))
        values = dict(scalars(pred))
        for path, field in scalars(gold):
            guess = values.get(path, {})
            read = guess.get("state") == "read"
            if field["state"] != "read":
                if read:
                    counts["populated_absent" if field["state"] == "absent"
                           else "populated_uncertain"] += 1
                continue
            convert = Decimal if path.endswith(".quantity") else normalize
            hit = read and convert(field["value"]) == convert(guess["value"])
            for group in ("all", f"type/{kind}", f"family/{family}",
                          f"degradation/{degradation}", f"field/{path}"):
                counts[f"{group}/eligible"] += 1
                counts[f"{group}/hits"] += int(hit)
    return counts


def signature(finding):
    links = frozenset((e["page_id"], e["path"]) for e in finding["evidence"])
    return finding["rule"], finding["target"], links, frozenset(finding["inventory"])


def score_findings(expected, actual):
    """Call once per claim. Repeated predictions consume at most one gold match."""
    remaining = Counter(map(signature, expected))
    targets = {key[:2] for key in remaining}
    counts = Counter(claims=1, clean=int(not expected), matched=0, unmatched=0,
                     wrong_links=0, prompts=0, matched_prompts=0,
                     planted=sum(e["rule"] != "please_verify" for e in expected))
    for finding in actual:
        key = signature(finding)
        prompt = key[0] == "please_verify"
        if prompt:
            counts["prompts"] += 1
        if remaining[key]:
            remaining[key] -= 1
            counts["matched_prompts" if prompt else "matched"] += 1
        elif not prompt:
            counts["unmatched"] += 1
            if key[:2] in targets and key not in remaining:
                counts["wrong_links"] += 1
    counts["false_alarms"] = int(not expected and counts["unmatched"] > 0)
    counts["missed"] = counts["planted"] - counts["matched"]
    return counts


def ratio(counts, numerator, denominator):
    return counts[numerator] / counts[denominator] if counts[denominator] else None


def score_claim(claim, outputs, expected, family, degradation, *,
                encounter=False, complete=False, additive=False):
    """Score raw predictions and run rules without replacing failures with gold."""
    pages = []
    counts = score_pages(claim, outputs, family, degradation, predicted_pages=pages)
    predicted = claim.model_copy(update={"pages": pages})
    findings = check(predicted, encounter=encounter, complete=complete, additive=additive)
    counts.update(score_findings(expected, findings))
    return counts, findings
