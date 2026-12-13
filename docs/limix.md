# LimiX-2: download and set up

[LimiX-2](https://huggingface.co/stable-ai/LimiX-2-1016) is a tabular foundation model from Stable AI.
It is **optional**: everything else in Hammerlane runs without it. Its code comes from GitHub and its
weights from Hugging Face.

## Licence: read this first

The weights are released under the **StableAI LimiX Non-Commercial License v1.0**. Commercial use
needs a separate agreement with Stable AI, and the licence treats internal business use, consulting
and hosted services as commercial. Read the
[licence file](https://huggingface.co/stable-ai/LimiX-2-1016/blob/main/LICENSE) before using the model
at work. This repository does not include or redistribute the weights. If you publish results, name
the model "LimiX".

## What you need

| | |
|---|---|
| Python | **3.12 or newer** (the rest of Hammerlane runs on 3.10) |
| Disk | 1.6 GB for the weights, plus PyTorch |
| Memory | The benchmark peaked at about 4 GB |
| GPU | Not required. A GPU is used if PyTorch finds one |

## Pinned versions

| Component | Version |
|---|---|
| Code | [limix-ldm-ai/LimiX](https://github.com/limix-ldm-ai/LimiX) at commit `a917fa0` |
| Weights | [stable-ai/LimiX-2-1016](https://huggingface.co/stable-ai/LimiX-2-1016), revision `bbbf26c5316c6f2f7a994063447ab3deaedc8ec5`, file `LimiX-2-1016.ckpt` (1,625,774,719 bytes) |
| Weights SHA-256 | `7522fdeefeb02a84efc5e87e30c6c906d26bdd08a8b5fed4f86867faabf94d4b` |
| Config | `cls_default_noretrieval_v2.json` |

Both projects have moved on since these commits, and their newer README instructions may not match.
Note too that the example code on the model page refers to the older `stable-ai/LimiX-2` repository.
Use `LimiX-2-1016`.

## Step 1: get the code

From the Hammerlane folder, with your virtual environment active:

```bash
git clone https://github.com/limix-ldm-ai/LimiX
git -C LimiX checkout a917fa0
python -m pip install -e LimiX
```

This also installs PyTorch and the other dependencies, which is a large download.

## Step 2: download the weights from Hugging Face

No account or access request was needed when this was written. Pick one way.

**With the Hugging Face command line tool:**

```bash
python -m pip install -U huggingface_hub
hf download stable-ai/LimiX-2-1016 LimiX-2-1016.ckpt --revision bbbf26c5316c6f2f7a994063447ab3deaedc8ec5 --local-dir models
```

If your shell cannot find `hf`, replace it with `python -m huggingface_hub.cli.hf`.

**With curl** (on Windows PowerShell, type `curl.exe`, and create the folder first with
`New-Item -ItemType Directory -Force models`):

```bash
mkdir -p models
curl -L -o models/LimiX-2-1016.ckpt https://huggingface.co/stable-ai/LimiX-2-1016/resolve/bbbf26c5316c6f2f7a994063447ab3deaedc8ec5/LimiX-2-1016.ckpt
```

**From the browser:** open the
[files page](https://huggingface.co/stable-ai/LimiX-2-1016/tree/bbbf26c5316c6f2f7a994063447ab3deaedc8ec5),
click the download icon next to `LimiX-2-1016.ckpt`, and move the file into `models/`.

`models/` and `LimiX/` are ignored by git, so they cannot be committed by accident.

## Step 3: check the file

macOS and Linux (`shasum -a 256` on macOS):

```bash
sha256sum models/LimiX-2-1016.ckpt
```

Windows PowerShell:

```powershell
(Get-FileHash models\LimiX-2-1016.ckpt -Algorithm SHA256).Hash.ToLower()
```

The result must equal the SHA-256 in the table above.

## Step 4: tell Hammerlane where they are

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

These last for the current terminal only. `LIMIX_CONFIG_DIR` overrides the config folder, which
defaults to `LIMIX_SRC/config`.

## Step 5: try it

First confirm that everything is found. This prints `True` without loading the weights:

```bash
python -c "from hammerlane import limix_scorer; print(limix_scorer.is_available())"
```

Then run a small check: 500 context rows and 200 test rows.

```bash
python -m hammerlane benchmark --models limix --features base --limix-features base --context-rows 500 --test-rows 200 --repeats 1 --out runs/limix-check
```

It took about 25 seconds on a laptop-class CPU. A score from 200 test rows is very noisy, so use it only
to see that the model runs.

## Step 6: run the full benchmark

```bash
python -m hammerlane benchmark
```

Once the two variables are set, LimiX is included automatically. Without a GPU it is the slow part:

| Features | Time per split (5,000 context, 5,000 test) |
|---|---|
| 29 | 8 to 10 minutes |
| 68 | 16 to 20 minutes |

Three splits and both feature sets take well over an hour. Results are saved after every model, so a
stopped run continues with `--resume`. Add `--out runs/full` to keep the published results unchanged.

## How it is called

[`limix_scorer.py`](../hammerlane/limix_scorer.py) has the same two methods as every other model:

- `fit(X, y)` stores the labelled context rows. Nothing is trained.
- `predict_pd(X)` returns the probability of a crash for each row.

It runs **1 of the 32 ensemble pipelines** in the released config, to make a CPU run possible. Say so
when you report numbers: it is not the model's best-case accuracy.

## Troubleshooting

| Message or symptom | What to do |
|---|---|
| `Set LIMIX_MODEL_PATH and LIMIX_SRC` | The variables are not set in this terminal. Repeat step 4 |
| `Not found: ...` | A variable points at the wrong place. Check the path in the message |
| `limix_scorer.is_available()` prints `False` | A path is wrong, or PyTorch is not installed |
| `No module named ...` while predicting | Run `python -m pip install -e LimiX` in the same environment |
| `pip` refuses LimiX for the Python version | Use Python 3.12 or newer |
| Very slow | Expected on a CPU. Use fewer `--test-rows` or `--repeats` while experimenting |

On a CPU-only machine LimiX still imports `triton`; the wrapper supplies a stand-in, so there is
nothing to install.
