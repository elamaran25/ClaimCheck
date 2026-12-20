"""Text routing and evidence-linked checks. No generator or gold inputs."""
from collections import defaultdict
import re
import unicodedata

from ml.contracts import Claim

HEADINGS = {
    "bill": r"inpatient invoice|hospital bill",
    "report": r"laboratory report|lab report",
    "prescription": r"prescription",
    "discharge_summary": r"discharge summary",
}
DATES = {
    "bill": ("service_start", "service_end"),
    "report": ("collected_on", "reported_on"),
    "discharge_summary": ("admitted_on", "discharged_on"),
}
SUMMARY = ("subtotal", "discount", "tax", "total")


def normalize(value):
    if isinstance(value, str):
        return " ".join(unicodedata.normalize("NFC", value).split())
    return value


def classify(text):
    """Require an unambiguous heading in the opening lines."""
    lines = [normalize(line).casefold().removesuffix(" (continued)")
             for line in text.splitlines() if line.strip()][:5]
    matches = [kind for kind, pattern in HEADINGS.items()
               if any(re.fullmatch(rf"(?:.+ hospital )?(?:{pattern})", line) for line in lines)]
    return matches[0] if len(matches) == 1 else "unknown"


def check(claim: Claim, *, encounter=False, complete=False, additive=False):
    """Caller confirms grouping, complete inventory and additive invoice semantics."""
    inventory = [p.page_id for p in claim.pages]
    grouped = defaultdict(dict)

    def emit(rule, target, links):
        for page, path in links:
            grouped[rule, target][page.page_id, path] = None

    def verify(target, links):
        emit("please_verify", target, links)

    known = [p for p in claim.pages if p.extraction.type != "unknown"]
    for p in claim.pages:
        if p.extraction.type == "unknown":
            verify("document_type", [(p, "type")])

    for key in ("patient_name", "encounter_id"):
        reads, uncertain = [], []
        for p in known:
            field = getattr(p.extraction, key)
            if field.state == "read":
                reads.append((p, key))
            elif field.state != "absent":
                uncertain.append((p, key))
        if uncertain:
            verify(key, uncertain)
        values = {normalize(getattr(p.extraction, key).value) for p, _ in reads}
        if len(values) > 1:
            emit("identity" if encounter else "please_verify", key, reads)

    bills, references, reports = [], defaultdict(list), defaultdict(list)
    unresolved = []
    for p in known:
        e = p.extraction
        if e.type in DATES:
            start, end = DATES[e.type]
            a, b = getattr(e, start), getattr(e, end)
            links = [(p, start), (p, end)]
            if a.state == b.state == "read":
                if a.value > b.value:
                    emit("date_order", e.type, links)
            elif a.state != "absent" or b.state != "absent":
                verify(e.type, links)
        if e.type == "bill":
            bills.append(p)
        elif e.type == "report":
            if e.report_id.state == "read":
                reports[normalize(e.report_id.value)].append((p, "report_id"))
            else:
                unresolved.append((p, "report_id"))
        elif e.type == "discharge_summary":
            for i, ref in enumerate(e.references):
                link = (p, f"references[{i}]")
                # v1 synthetic report IDs are distinct from free-text test names.
                if ref.state == "read" and re.fullmatch(r"LAB-[A-Za-z0-9]+", normalize(ref.value)):
                    references[normalize(ref.value)].append(link)
                else:
                    verify("report_reference", [link])

    files = defaultdict(list)
    for p in known:
        files[p.file_id].append(p)
    coherent = all(
        p.page_number == i and p.extraction.type == pages[0].extraction.type
        and p.extraction.continuation == ("first" if i == 1 else "continued")
        for pages in files.values()
        for i, p in enumerate(sorted(pages, key=lambda page: page.page_number), 1)
    )
    for ref, links in references.items():
        matches = reports[ref]
        if len(matches) == 1 and encounter:
            continue
        if (matches or unresolved or not encounter or not complete or len(known) != len(inventory)
                or not coherent):
            verify(ref, links + matches + unresolved)
        else:
            emit("missing_paper", ref, links)

    if bills:
        bills.sort(key=lambda p: p.page_number)
        first = bills[0]
        valid = (complete and additive and coherent and len(known) == len(inventory)
                 and all(p.file_id == first.file_id and p.extraction.items for p in bills)
                 and all(getattr(p.extraction, key).state == "absent"
                         for p in bills[:-1] for key in SUMMARY))
        ids = {normalize(p.extraction.invoice_id.value) for p in bills
               if p.extraction.invoice_id.state == "read"}
        if not valid or len(ids) > 1 or any(p.extraction.invoice_id.state not in ("read", "absent")
                                           for p in bills):
            verify("invoice", [(p, "invoice_id") for p in bills])
        else:
            last = bills[-1]
            e = last.extraction
            lines = [(p, f"items[{i}].amount", item.amount)
                     for p in bills for i, item in enumerate(p.extraction.items)]
            missing = [(p, path) for p, path, field in lines if field.state != "read"]
            if missing:
                verify("line_amount", missing)
            elif e.subtotal.state == "read" and sum(f.value for _, _, f in lines) != e.subtotal.value:
                emit("bill_sum", "subtotal", [(p, path) for p, path, _ in lines] + [(last, "subtotal")])
            gaps = [key for key in SUMMARY if getattr(e, key).state != "read"]
            for key in gaps:
                verify(key, [(last, key)])
            if not gaps and e.subtotal.value - e.discount.value + e.tax.value != e.total.value:
                emit("bill_sum", "total", [(last, key) for key in SUMMARY])

    return [dict(rule=rule, target=target,
                 evidence=[dict(page_id=pid, path=path) for pid, path in links],
                 inventory=inventory if rule == "missing_paper" else [])
            for (rule, target), links in grouped.items()]
