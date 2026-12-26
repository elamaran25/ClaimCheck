"""Collect word geometry with the frozen browser pipeline on invoice pages only."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from ml import browser, parent

TRAIN = Path("runs/row-boxes-train")


def collect(jobs, output):
    invoices = {key: job for key, job in jobs.items() if job[1] == "bill"}
    assets = browser.assets()
    # Request TSV alongside text without changing the pinned Day 11 sources.
    script = assets["/compare.mjs"].read_text(encoding="utf8")
    for before, after in [
        ("recognize(await clean(blob))", "recognize(await clean(blob), {}, {text:true,tsv:true})"),
        ('let text = ""', 'let tsv = "", text = ""'),
        ("text = result.data.text", "text = result.data.text; tsv = result.data.tsv"),
        ("{id,sha,text,raw", "{id,sha,tsv,text,raw"),
    ]:
        if script.count(before) != 1:
            raise ValueError("Unexpected browser script")
        script = script.replace(before, after)
    output.mkdir(exist_ok=False, parents=True)
    with TemporaryDirectory() as folder:
        path = Path(folder) / "geometry.mjs"
        path.write_text(script, encoding="utf8")
        assets["/compare.mjs"] = path
        with patch.object(browser, "assets", return_value=assets):
            browser.browser(invoices, output)


if __name__ == "__main__":
    collect(parent.requests(browser.training())[0], TRAIN)
