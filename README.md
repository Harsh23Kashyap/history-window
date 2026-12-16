# History Window

An interactive averaging-history planner based on Harvey, Liaw and Randhawa's *Tight analyses for subgradient descent I: Lower bounds* (2024).

[Explore the saved study](https://harsh23kashyap.github.io/history-window/) · [Findings](FINDINGS.md) · [Frozen protocol](PROTOCOL.md)

## What happened

Across 174 stopping cases, a power-of-two prefix-checkpoint mean is better than an exact half-history mean 27 times, ties 120 times and is worse 27 times. It ties a raw-history control with the same support throughout. All 12 registered final-horizon primary comparisons tie because the power-of-two horizons align their windows by design. These are finite deterministic adversarial constructions, not training benchmarks or a new optimizer.

The practical contribution is a source-bound review tool: choose construction, horizon and saved stopping point; compare 10 output rules, inspect the actual trajectory and averaging support, save notes and export a review with a data checksum. First 32 coordinate previews are labelled; full vectors are saved in analysis/first/vectors.npz. The browser runs no optimizer.

## Reproduce

Python 3.14.7 and NumPy 2.4.4 were used locally. No GPU or private data is required.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/check_release.py
python scripts/build_site.py
python -m http.server --directory _site 8000
```

The release check checks all saved source projections and independently validates the source trajectories, then generates a complete fresh run in analysis/fresh and requires byte equality. It intentionally refuses to overwrite an existing fresh directory. The 11 original scientific seals must stay unchanged. The independent checker imports neither the model nor collector. Published first outputs and the original local repeat are preserved.

## Source and limits

Nicholas J. A. Harvey, Chris Liaw and Sikander Randhawa, *Tight analyses for subgradient descent I: Lower bounds*, Open Journal of Mathematical Optimization 5 (2024), article 4. [Paper and DOI 10.5802/ojmo.31](https://numdam.org/articles/10.5802/ojmo.31/), CC BY 4.0. Original source credit belongs to the authors; own code is MIT.

The initial point is already a known minimizer and is excluded from ordinary produced-point averages. The source oracle moves away from it. Objectives depend on the chosen horizon. Source final-horizon bounds are not extended to intermediate stops. Fixed-time and infinite-dimensional constructions are not reproduced. A known stopping point can use a single suffix aggregate; the checkpoint policy's three aggregate vectors are not a universal memory advantage, and the audit collector retains full histories. No proof certification or real-training benefit is claimed.

## Interface verification

All 174 cases and 10 rule buttons were traversed locally. Review export contents, save/restore/undo, editor cancellation/rebinding, keyboard slider, real404/checksum rejection/retry, finite saved-step playback and offscreen stopping were checked in native Chrome. 390 px phone with actual 36 px body text at 200% and 820 px tablet showed no document overflow. Browser appearance was dark. Spoken screen-reader output, OS reduced-motion, a full keyboard audit, light-mode visual review and official performance scores remain separate manual checks; no certification is implied.

## Cross-platform check

The first Linux run49864664704 independently validated the complete saved and fresh runs, but exact comparison of all four output files failed. That failure remains in Actions. The original exact-byte script is unchanged. The separate cloud gate compares every JSON field and all full-vector arrays using the protocol’s original rtol2e-12/atol2e-13, while requiring exact integer/string/shape/dtype agreement. It records actual differences and uploads fresh outputs even on failure. Numerical consistency on Linux is distinct from the byte-identical local Mac repeat. Pages always serves the original sealed study.
