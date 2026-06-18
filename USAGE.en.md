# Quick start

[🇺🇦 Українська](USAGE.md)  ·  **🇬🇧 English**

> Part of the documentation of [“Binary Search: a step-by-step walkthrough”](README.en.md). This page covers installation and running the examples and tests. For the repository layout see [PROJECT_STRUCTURE.en.md](PROJECT_STRUCTURE.en.md).

> **Python ≥ 3.8 required.** The code uses `from __future__ import annotations`, so it runs on 3.8+ (developed and tested on 3.12).

```bash
# 1. Dependencies
pip install -r requirements.txt
# or install the package in development mode:
pip install -e .
# (optional) MP4 video for the animations without root — adds ffmpeg from imageio-ffmpeg:
pip install -e ".[video]"

# 2. Reproduce all figures and text output (English → docs/images/en/)
python examples/00_intuition.py en          # intuition: guess the number + one window narrowing
python examples/01_intro.py en              # main case [1..24], searching for 15 (step-by-step)
python examples/02_complexity.py en         # logarithm, O(log n) complexity + chart vs linear
python examples/03_variants.py en           # recursion + bounds lower_bound/upper_bound on duplicates
python examples/04_animations.py en         # GIF+MP4 animations: search in motion (found / absent)
python examples/05_code_walkthrough.py en   # "code ↔ array" panels
python examples/06_full_walkthrough.py en   # full trace (8 frames) + auto-block in README

# 3. The same in Ukrainian (→ docs/images/) — drop the `en` argument:
python examples/01_intro.py
python examples/04_animations.py
```

The seven scripts together generate **21 static figures** (`.png`), **4 GIF animations** (`.gif`) and **4 MP4 videos** (`.mp4`) in [`docs/images/en/`](docs/images/en) and print text output to the console; with the `en` argument the same media in English go to [`docs/images/en/`](docs/images/en). The `06_full_walkthrough.py` example additionally updates the full-trace block in the README between the `<!-- WALKTHROUGH:START/END -->` markers (idempotently). They run in a few seconds (animations — up to half a minute). **MP4** is encoded only if `ffmpeg` is available (system or from `imageio-ffmpeg`); without it only GIFs are built — the build does not fail.

Check the algorithm's correctness (results cross-checked with a linear scan, `bisect` and recursion):

```bash
python tests/test_core.py     # core correctness (no external dependencies)
python tests/test_smoke.py    # smoke: rendering, GIF and i18n do not fail (matplotlib, pillow)
# or both via pytest (pip install -e ".[dev]"):
pytest
```

The `test_core.py` tests cover: `binary_search` returns the correct index (the value at it equals `x`) or `-1`; the recursive variant gives the same result; the bounds `lower_bound`/`upper_bound` match `bisect.bisect_left`/`bisect.bisect_right` (including on duplicates); the step count is `≤ ⌊log2 n⌋ + 1`; results agree with a linear scan on the same **sorted** data; `is_sorted` detects disorder; edge cases (empty array, single element, the ends, out of range) and a series of random sorted arrays. The `test_smoke.py` smoke tests check that all drawing functions (including the window frame, the comparison chart and the logarithm explainer) and GIF assembly run without errors, that the full-trace invariant holds, and that **all Cyrillic labels have an English translation** (the `missing_translations` audit).

Minimal library usage:

```python
from binary_search import binary_search, lower_bound, upper_bound, count_steps

arr = [1, 3, 5, 8, 10, 12, 15, 18, 20, 22, 24]
print(binary_search(arr, 15))             # 6
print(count_steps(arr, 15))               # 3
print(binary_search([2, 3, 4, 10, 40], 10))  # 3
print(lower_bound([1, 2, 2, 2, 3, 4], 2)) # 1 (first occurrence)
print(upper_bound([1, 2, 2, 2, 3, 4], 2)) # 4 (past the last occurrence)
```
