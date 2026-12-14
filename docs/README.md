# Documentation

| Read this | To |
|---|---|
| [Tutorial](tutorial.md) | Understand the question, the data and what is predicted, hands on |
| [Dataset guide](datasets.md) | See every source field and the traps in the files |
| [Feature dictionary](features.md) | Look up what each of the 68 features means |
| [Methodology](methodology.md) | Check how models are compared, and the limits |
| [LimiX-2 setup](limix.md) | Download the foundation model from Hugging Face and run it |
| [Results guide](../benchmarks/README.md) | Read the saved result files |

New here? Read them in the order above, as far as you need.

## Where things live

| Path | Contents |
|---|---|
| `hammerlane/data.py` | Downloads and loaders |
| `hammerlane/included.py` | Reads and writes the included data |
| `hammerlane/features.py` | Builds the table and labels; describes the base features |
| `hammerlane/engineering.py` | The engineered features, each declared once |
| `hammerlane/models.py` | The models and their fixed settings |
| `hammerlane/limix_scorer.py` | LimiX-2 wrapper |
| `hammerlane/metrics.py` | Metrics, including the size-adjusted AUC |
| `hammerlane/benchmark.py`, `ablation.py` | The two experiments |
| `hammerlane/cli.py` | `python -m hammerlane ...` |
| `examples/` | Two short scripts used by the tutorial |
| `scripts/` | Rebuilds the feature dictionary, images, included data and time-test table |
| `tests/` | Tests; no download needed |
| `benchmarks/results/` | Published results |
| `data/benchmark/` | The data the published results use |
| `data/raw/` | Original federal files; anything else you download there is ignored |
