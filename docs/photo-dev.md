# Synthetic camera views · photo-dev-v1

Use for local development only. [Print fixtures](print-dev.md) and their [original fictional claims](truth-dev.md) supply all content. No external images, new fonts, test layouts or models are involved. No external dataset distribution licence has been granted.

## Reproduce

Run in the project environment from the repository root.

```sh
python -m pip install -r requirements.txt
python -m data.photo
python -m data.check_photos data/generated/photo-dev-v1/29d68363496b55b4ca5fb58b61501ebb31aee9197007c94b789b4a9ff2cc47c2
python -m unittest discover -s tests -v
```

Use the directory printed by the generator if different. Its name hashes settings including package versions and the parent manifest digest. The generator accepts `--seed` and `--repeats`, rebuilds both parents in memory and checks existing output bytes before reuse. Open the generated `index.html` for representative comparisons at full resolution. Use only the run's manifest for enumeration.

The default seed 20261215 with one pass produced 1,328 JPEGs from 332 pages. Each level has 166 train and 166 validation pages. The local manifest SHA-256 is `3a043dfaaf3ff3e7e2c26dd0c73fc33c6dce2b6f18505bf1b973ccf9db01ffd4`. Different machines and codec builds may change bytes.

## Views and labels

- Clean is a straight PDFium raster encoded as JPEG.
- Mild adds a coloured surface, in-frame rotation and perspective, lighting variation, noise, light blur and compression.
- Moderate strengthens perspective and blur, lowers exposure and adds a soft shadow and a simulated paper crease.
- Severe uses stronger JPEG compression and additionally covers a readable scalar on the source bitmap before warping. The affected label becomes unreadable with null raw and value. Existing unreadable values stay unreadable.

Each view has a seed derived from the run seed, source page and level. The manifest gives the PDF hash, family, split, claim, file, page number and ID, image and label hashes, JPEG quality, masked field and geometry. Apply the homogeneous matrix to PDF points and divide by the final coordinate to obtain pixels from the upper left. Field corners follow the original top left, top right, bottom right and bottom left. Use the same level throughout a claim. Keep all views with their parent family and split.

Only image pixels are model inputs. Each JSON sidecar is a candidate Page label. Only its extraction object can become a training target. All camera views carry `review_required`. Exclude them from training and scoring until legibility is reviewed. Mark any further obscured values unreadable and revalidate expected evidence before use. A hidden operand may turn a planted finding into a verification request. Never copy the parent ledger blindly.

## Verification and limitations

The checker verifies completeness, source links, hashes, JPEG dimensions, projected field corners, mask interiors and labels. It cannot determine human readability. The fold is a lighting effect, and deliberate rectangular masks are artificial cues. This set contains simulated camera views only. See the [Day 8 audit](audit-dev.md) for duplicate screening and readability limits.

In addition to the [print dependencies](print-dev.md), NumPy lists BSD-3-Clause, 0BSD, MIT, Zlib and CC0-1.0. The headless OpenCV wheel lists MIT packaging and Apache-2.0 for OpenCV. Retain applicable bundled third-party notices if redistributing dependencies. See the installed package notices and [version pins](../requirements.txt).
