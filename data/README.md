# Data

| Folder | Contents | In git? |
|---|---|---|
| [`benchmark/`](benchmark/README.md) | The data the published results use, without personal details | yes |
| `raw/` | Original federal files, if you download them | **no** |

You do not need to download anything to run the benchmark.

To check the data against its sources, or to use another snapshot or every carrier:

```bash
python -m hammerlane download
```

**The original census file holds personal contact details.** Do not copy, publish or commit anything
from `data/raw/`.

Sources, fields, known problems and terms of use are in the [dataset guide](../docs/datasets.md).
