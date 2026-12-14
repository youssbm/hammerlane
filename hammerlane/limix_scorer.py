"""LimiX-2 in-context classifier. This is a changed copy of the OpenCashFlow adapter.

There is no training step. ``fit`` keeps the labeled reference rows, and ``predict_pd`` runs the
frozen checkpoint. The weights have the StableAI LimiX Non-Commercial License v1.0 and are not in
this repository.

Set ``LIMIX_MODEL_PATH`` to ``LimiX-2-1016.ckpt``. Set ``LIMIX_SRC`` to a copy of the LimiX code.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import sys
import types
from pathlib import Path

import numpy as np

CONFIG_NAME = "cls_default_noretrieval_v2.json"


class LimiXUnavailableError(RuntimeError):
    """The LimiX code, checkpoint or configuration is not available."""


def _paths() -> tuple[Path, Path, Path]:
    model = os.getenv("LIMIX_MODEL_PATH")
    source = os.getenv("LIMIX_SRC")
    if not model or not source:
        raise LimiXUnavailableError("Set LIMIX_MODEL_PATH and LIMIX_SRC. Refer to the README.")
    config = Path(os.getenv("LIMIX_CONFIG_DIR", str(Path(source) / "config"))) / CONFIG_NAME
    for path in (Path(model), Path(source), config):
        if not path.exists():
            raise LimiXUnavailableError(f"File or folder not found: {path}")
    return Path(model), Path(source), config


def is_available() -> bool:
    try:
        _paths()
    except LimiXUnavailableError:
        return False
    return importlib.util.find_spec("torch") is not None


def _install_shims() -> None:
    """LimiX always imports triton and nvtx. A CPU does not use them."""
    if "triton" not in sys.modules and importlib.util.find_spec("triton") is None:
        language = types.ModuleType("triton.language")
        language.constexpr = int
        triton = types.ModuleType("triton")
        triton.jit = lambda fn=None, **_: fn if fn is not None else (lambda f: f)
        triton.next_power_of_2 = lambda n: 1 << (n - 1).bit_length()
        triton.language = language
        sys.modules["triton"] = triton
        sys.modules["triton.language"] = language
    if "nvtx" not in sys.modules and importlib.util.find_spec("nvtx") is None:

        class _Annotation:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return None

        nvtx = types.ModuleType("nvtx")
        nvtx.annotate = lambda *args, **kwargs: _Annotation()
        sys.modules["nvtx"] = nvtx


class LimiXScorer:
    def __init__(self, seed: int = 0, n_pipelines: int = 1, batch_size: int = 1000) -> None:
        self.seed = seed
        self.n_pipelines = n_pipelines
        self.batch_size = batch_size
        self._predictor = None

    def fit(self, X, y):
        self._columns = list(X.columns)
        self._fill = X.median().fillna(0)
        self._X = self._matrix(X)
        self._y = np.asarray(y).astype(int)
        return self

    def _matrix(self, X) -> np.ndarray:
        return np.ascontiguousarray(X[self._columns].fillna(self._fill).to_numpy(np.float32))

    def _load(self):
        if self._predictor is None:
            model, source, config_path = _paths()
            _install_shims()
            if str(source) not in sys.path:
                sys.path.insert(0, str(source))
            import torch
            from inference.predictor import LimiXPredictor

            config = json.loads(config_path.read_text(encoding="utf-8"))
            config["pipelines"] = config["pipelines"][: self.n_pipelines]
            for name, value in (
                ("RANK", "0"),
                ("WORLD_SIZE", "1"),
                ("MASTER_ADDR", "127.0.0.1"),
                ("MASTER_PORT", "29500"),
            ):
                os.environ.setdefault(name, value)
            cache = Path.home() / ".cache" / "hammerlane" / "limix"
            cache.mkdir(parents=True, exist_ok=True)
            self._predictor = LimiXPredictor(
                device=torch.device("cuda" if torch.cuda.is_available() else "cpu"),
                model_path=str(model),
                inference_config=config,
                mix_precision=False,
                seed=self.seed,
                softmax_temperature=0.9,
                deterministic=False,
                cache_dir=str(cache),
            )
        return self._predictor

    def predict_pd(self, X) -> np.ndarray:
        predictor = self._load()
        query = self._matrix(X)
        digest = hashlib.sha256(self._X.tobytes() + self._y.tobytes()).hexdigest()[:16]
        out = []
        for start in range(0, len(query), self.batch_size):
            proba = predictor.predict(
                self._X,
                self._y,
                query[start : start + self.batch_size],
                task_type="Classification",
                unique_dataset_name=f"hammerlane-{self.seed}-{digest}",
            )
            proba = np.asarray(proba, dtype=float)
            out.append(proba[:, 1] if proba.ndim == 2 else proba)
        return np.concatenate(out)
