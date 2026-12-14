# Documentation

| Page | Use it to |
|---|---|
| [Tutorial](tutorial.md) | Understand the question, the data and the prediction, with practical steps |
| [Dataset guide](datasets.md) | Find each source field and the problems in the files |
| [Feature dictionary](features.md) | Find the meaning of each of the 68 features |
| [Feature name changes](feature-names.md) | Find the new name of an old feature name |
| [Methodology](methodology.md) | Learn how we compare the models, and the limits |
| [LimiX-2 setup](limix.md) | Download the foundation model from Hugging Face and run it |
| [Results guide](../benchmarks/README.md) | Read the saved result files |

If you are new, read the pages in this order. Stop when you have sufficient information.

## Location of the parts

| Path | Contents |
|---|---|
| `hammerlane/data.py` | Downloads and loaders |
| `hammerlane/included.py` | Reads and writes the included data |
| `hammerlane/features.py` | Makes the table and labels; gives the base features |
| `hammerlane/engineering.py` | The engineered features, each with one declaration |
| `hammerlane/models.py` | The models and their settings |
| `hammerlane/limix_scorer.py` | Connection to LimiX-2 |
| `hammerlane/metrics.py` | Metrics, with the AUC that removes the effect of size |
| `hammerlane/benchmark.py`, `ablation.py` | The two experiments |
| `hammerlane/cli.py` | `python -m hammerlane ...` |
| `examples/` | Two short scripts for the tutorial |
| `scripts/` | Make the feature dictionary, images, included data and time test table |
| `tests/` | Tests; no download is necessary |
| `benchmarks/results/` | Published results |
| `data/benchmark/` | The data of the published results |
| `data/raw/` | Original federal files; Git ignores other files that you download there |
