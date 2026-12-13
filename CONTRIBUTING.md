# Contributing

Fixes, new models, new features and results on other snapshots are welcome.

## Set up

```bash
python -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -e ".[trees,dev]"
```

## Before a pull request

```bash
python -m ruff check hammerlane tests scripts examples
python -m ruff format --check hammerlane tests scripts examples
python -m pytest -q
```

Tests need no download: they use made-up data and `data/benchmark/`.

## Rules

[AGENTS.md](AGENTS.md) lists the rules that keep results honest. The short version:

- Features may only use what was known on the snapshot date.
- Every model is tested on the same rows, and reported with `within_band_auc` and the `size_only`
  baseline.
- Decide on a feature block before testing it.
- Never commit anything from `data/raw/`, and never put real carrier names, contacts or numbers in
  tests or examples.

## Adding a feature

Declare it in `engineering.SPECS` (or `features.BASE_SPECS` for a source field), compute it, then run
`python scripts/make_feature_docs.py`. A test fails if the dictionary is out of date.

## Adding a model

Add a factory to `REGISTRY` in `hammerlane/models.py` that returns an object with `fit(X, y)` and
`predict_pd(X)`. Fix its settings in that file.

## Reporting results

State the snapshot, the split, the training rows, the number of repeats and the device. For LimiX,
give the model name, checkpoint, code commit, config and number of ensemble pipelines.
