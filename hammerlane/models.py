"""The contenders. Every model exposes ``fit(X, y)`` and ``predict_pd(X)``."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler

from hammerlane.features import SIZE_FEATURES


def _log1p(X):
    return np.log1p(np.clip(X, 0, None))


class Sklearn:
    """Wrap any scikit-learn classifier, optionally restricted to some columns."""

    def __init__(self, estimator, columns: list[str] | None = None) -> None:
        self.estimator = estimator
        self.columns = columns

    def _select(self, X):
        return X[self.columns] if self.columns else X

    def fit(self, X, y):
        self.estimator.fit(self._select(X), y)
        return self

    def predict_pd(self, X) -> np.ndarray:
        return self.estimator.predict_proba(self._select(X))[:, 1]


def _logistic():
    return make_pipeline(
        SimpleImputer(strategy="median"),
        FunctionTransformer(_log1p),
        StandardScaler(),
        LogisticRegression(max_iter=5000),
    )


def size_only(seed: int) -> Sklearn:
    """The baseline to beat: how big is the fleet, and nothing else."""
    return Sklearn(_logistic(), columns=SIZE_FEATURES)


def logistic(seed: int) -> Sklearn:
    return Sklearn(_logistic())


def lightgbm(seed: int) -> Sklearn:
    from lightgbm import LGBMClassifier

    return Sklearn(
        LGBMClassifier(
            n_estimators=300,
            learning_rate=0.02,
            num_leaves=15,
            min_child_samples=40,
            subsample=0.8,
            subsample_freq=1,
            colsample_bytree=0.8,
            reg_lambda=1.0,
            random_state=seed,
            verbose=-1,
        )
    )


def xgboost(seed: int) -> Sklearn:
    from xgboost import XGBClassifier

    return Sklearn(
        XGBClassifier(
            n_estimators=300,
            learning_rate=0.02,
            max_depth=4,
            min_child_weight=5,
            subsample=0.8,
            colsample_bytree=0.8,
            reg_lambda=1.0,
            eval_metric="logloss",
            random_state=seed,
        )
    )


def limix(seed: int):
    from hammerlane.limix_scorer import LimiXScorer

    return LimiXScorer(seed=seed)


REGISTRY: dict[str, Callable] = {
    "size_only": size_only,
    "logistic": logistic,
    "lightgbm": lightgbm,
    "xgboost": xgboost,
    "limix": limix,
}
