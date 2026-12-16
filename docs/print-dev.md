# Synthetic PDF data card · print-dev-v1

Use these original English fixtures for local development. They inherit [truth-dev-v1](truth-dev.md) and its limitations. No outside hospital data, model or test layout is involved. No external dataset distribution licence has been granted.

From the repository root in an isolated Python environment run

```sh
python -m pip install -r requirements.txt
python -m data.generate
python -m data.render
python -m unittest discover -s tests -v
```

Pass matching `--seed` and `--repeats` arguments to both generators for alternate fixtures. Rendering rebuilds truth in memory. The default seed 20261215 and one pass produce 328 PDFs covering 332 pages. Output stays under ignored `data/generated/print-dev-v1/<manifest SHA-256>/`. The local default digest was `cf1af9bce39badd406728342d3ba6a552c7e2aad7f78f29f75e352345aebcb54`. Repeating a run compares bytes and refuses conflicting files. Cross-platform byte identity is unverified.

Lotus uses a bordered grid and Cedar uses compact reordered columns for training. Indigo uses paired blocks and Saffron uses stacked rows for validation. Each source file becomes one A4 PDF. Continued bills repeat headers and reserve totals for the final page. Incorrect amounts and dates retain their raw strings. Omitted reports have no PDF. Unreadable totals are opaque marks with no underlying text. This is an artificial cue. Pages are sparse and have no camera effects.

The manifest links each PDF hash to its family, split, claim, file and ordered source pages. Join to the parent manifest by its digest and claim ID for the mutation ledger. Field paths map to [left, bottom, right, top] in PDF points from the lower left. Absent values have no rectangle. Keep both manifests, paths and labels out of model inputs. Use page pixels for vision experiments. Native PDF text is a separate input path.

## Local dependencies and checks

ReportLab (BSD) embeds subsets of its bundled Bitstream Vera regular and bold faces. The Bitstream Vera licence permits embedding and redistribution with notices. Keep the copied `font-license.txt` with the generated set. The manifest records font hashes and renderer version. No font binaries are tracked. PDFium via pypdfium2 (Apache-2.0 or BSD-3-Clause with bundled dependency notices) checks bounded PDF text. Pillow (MIT-CMU) checks mask pixels. ReportLab also installs charset-normalizer (MIT). See installed package notices and [pins](../requirements.txt). Poppler's pdftoppm was used locally for visual review only.

The tests compare every default source location and populated field with PDF text, check masked regions and verify continuation markers. Inspect representative pages separately for clipping and layout. These checks do not measure OCR, real-world performance or split leakage.
