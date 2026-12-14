# How to contribute

We welcome corrections, new models, new features and results for other snapshots.

## Setup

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

No download is necessary for the tests. They use made-up data and `data/benchmark/`.

## Rules

[AGENTS.md](AGENTS.md) lists the rules that keep the results honest. These are the most important
ones:

- A feature can use only the data that was available on the snapshot date.
- Test all models on the same rows.
- Report `within_band_auc` and the `size_only` baseline for each new model.
- Make the decision about a feature block before you test it.
- Do not add files to `data/raw/`.
- Never put the names, contact details or numbers of real carriers in tests or examples.

## Language and names

- Write all text in ASD-STE100 Simplified Technical English. This includes documents, comments and
  messages.
- Use short sentences and the active voice.
- Give each feature a name that tells the reader what the value is.
- Use full words in names. Do not use abbreviations.

## How to add a feature

1. Add a declaration to `engineering.SPECS`. For a source field, use `features.BASE_SPECS`.
2. Calculate the feature.
3. Run `python scripts/make_feature_docs.py`.

A test fails if the dictionary is not up to date.

## How to add a model

1. Add a function to `REGISTRY` in `hammerlane/models.py`. It must give an object with `fit(X, y)` and
   `predict_pd(X)`.
2. Put its settings in that file.

## How to report results

Give these items:

- the snapshot and the split
- the number of training rows
- the number of repeats
- the device.

For LimiX, also give the model name, the checkpoint, the code commit, the config and the number of
ensemble pipelines.
