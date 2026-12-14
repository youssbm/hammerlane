# LimiX-2: download and setup

[LimiX-2](https://huggingface.co/stable-ai/LimiX-2-1016) is a tabular foundation model from Stable AI.
It is **optional**. All other parts of Hammerlane operate without it. Its code comes from GitHub and
its weights come from Hugging Face.

## License: read this first

The **StableAI LimiX Non-Commercial License v1.0** applies to the weights. For commercial use, you
must have a different agreement with Stable AI. The license calls these uses commercial: internal
business use, consulting and hosted services.

Read the [license file](https://huggingface.co/stable-ai/LimiX-2-1016/blob/main/LICENSE) before you
use the model at work. This repository does not include or supply the weights. If you publish results,
give the model name "LimiX".

## Necessary items

| | |
|---|---|
| Python | **3.12 or newer** (the other parts of Hammerlane operate on 3.10) |
| Disk | 1.6 GB for the weights, plus PyTorch |
| Memory | The benchmark used a maximum of approximately 4 GB |
| GPU | Not necessary. The code uses a GPU if PyTorch finds one |

## Fixed versions

| Component | Version |
|---|---|
| Code | [limix-ldm-ai/LimiX](https://github.com/limix-ldm-ai/LimiX) at commit `a917fa0` |
| Weights | [stable-ai/LimiX-2-1016](https://huggingface.co/stable-ai/LimiX-2-1016), revision `bbbf26c5316c6f2f7a994063447ab3deaedc8ec5`, file `LimiX-2-1016.ckpt` (1,625,774,719 bytes) |
| Weights SHA-256 | `7522fdeefeb02a84efc5e87e30c6c906d26bdd08a8b5fed4f86867faabf94d4b` |
| Config | `cls_default_noretrieval_v2.json` |

The two projects changed after these commits. Their newer instructions can be different. The example
code on the model page uses the older `stable-ai/LimiX-2` repository. Use `LimiX-2-1016`.

## Step 1: get the code

Start your virtual environment in the Hammerlane folder. Then run:

```bash
git clone https://github.com/limix-ldm-ai/LimiX
git -C LimiX checkout a917fa0
python -m pip install -e LimiX
```

This also installs PyTorch and the other dependencies. The download is large.

## Step 2: download the weights from Hugging Face

On the date of this page, no account or access request was necessary. Use one of these procedures.

### With the Hugging Face command line tool

```bash
python -m pip install -U huggingface_hub
hf download stable-ai/LimiX-2-1016 LimiX-2-1016.ckpt --revision bbbf26c5316c6f2f7a994063447ab3deaedc8ec5 --local-dir models
```

If your shell cannot find `hf`, use `python -m huggingface_hub.cli.hf` as an alternative.

### With curl

On Windows PowerShell, type `curl.exe`. First make the folder with
`New-Item -ItemType Directory -Force models`.

```bash
mkdir -p models
curl -L -o models/LimiX-2-1016.ckpt https://huggingface.co/stable-ai/LimiX-2-1016/resolve/bbbf26c5316c6f2f7a994063447ab3deaedc8ec5/LimiX-2-1016.ckpt
```

### From the browser

1. Open the
   [files page](https://huggingface.co/stable-ai/LimiX-2-1016/tree/bbbf26c5316c6f2f7a994063447ab3deaedc8ec5).
2. Click the download icon adjacent to `LimiX-2-1016.ckpt`.
3. Move the file into `models/`.

Git ignores `models/` and `LimiX/`. Thus you cannot commit them accidentally.

## Step 3: check the file

macOS and Linux (on macOS, use `shasum -a 256`):

```bash
sha256sum models/LimiX-2-1016.ckpt
```

Windows PowerShell:

```powershell
(Get-FileHash models\LimiX-2-1016.ckpt -Algorithm SHA256).Hash.ToLower()
```

The result must be equal to the SHA-256 in the table above.

## Step 4: give Hammerlane the two locations

macOS and Linux:

```bash
export LIMIX_MODEL_PATH=$PWD/models/LimiX-2-1016.ckpt
export LIMIX_SRC=$PWD/LimiX
```

Windows PowerShell:

```powershell
$env:LIMIX_MODEL_PATH = "$PWD\models\LimiX-2-1016.ckpt"
$env:LIMIX_SRC = "$PWD\LimiX"
```

These values stay in the current terminal only. `LIMIX_CONFIG_DIR` changes the config folder. The
default folder is `LIMIX_SRC/config`.

## Step 5: try it

First make sure that the code finds all the items. This command prints `True` and does not load the
weights:

```bash
python -c "from hammerlane import limix_scorer; print(limix_scorer.is_available())"
```

Then do a small test with 500 context rows and 200 test rows:

```bash
python -m hammerlane benchmark --models limix --features base --limix-features base --context-rows 500 --test-rows 200 --repeats 1 --out runs/limix-check
```

The test was approximately 25 seconds long on a laptop CPU. A score from 200 test rows changes a lot.
Use it only to make sure that the model operates.

## Step 6: run the full benchmark

```bash
python -m hammerlane benchmark
```

If the two variables are set, the benchmark includes LimiX automatically. Without a GPU, LimiX is the
slow part.

| Features | Time for each split (5,000 context, 5,000 test) |
|---|---|
| 29 | 8 to 10 minutes |
| 68 | 16 to 20 minutes |

Three splits with the two feature sets are much longer than one hour. The benchmark saves the results
after each model. Thus `--resume` can continue a stopped run. To keep the published results unchanged,
add `--out runs/full`.

## How the code calls the model

[`limix_scorer.py`](../hammerlane/limix_scorer.py) has the same two methods as all the other models:

- `fit(X, y)` keeps the context rows with their labels. There is no training step.
- `predict_pd(X)` gives the probability of a crash for each row.

It uses **1 of the 32 ensemble pipelines** in the released config, so that a CPU run is possible. Tell
the reader this when you report numbers. It is not the best accuracy of the model.

## Problems and solutions

| Message or symptom | Solution |
|---|---|
| `Set LIMIX_MODEL_PATH and LIMIX_SRC` | The variables are not set in this terminal. Do step 4 again |
| `File or folder not found: ...` | A variable has an incorrect location. Check the path in the message |
| `limix_scorer.is_available()` prints `False` | A path is incorrect, or PyTorch is not installed |
| `No module named ...` during the prediction | Run `python -m pip install -e LimiX` in the same environment |
| `pip` rejects LimiX because of the Python version | Use Python 3.12 or newer |
| Very slow | This is usual on a CPU. During experiments, use fewer `--test-rows` or `--repeats` |

On a computer with only a CPU, LimiX still imports `triton`. The wrapper supplies a replacement. Thus
no installation is necessary.
