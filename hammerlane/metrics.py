"""The metrics.

``within_band_auc`` compares only carriers of a similar size, so the fleet size alone cannot
increase it.
"""

from __future__ import annotations

import numpy as np
from sklearn.metrics import (
    average_precision_score,
    brier_score_loss,
    log_loss,
    roc_auc_score,
    roc_curve,
)

FLEET_BANDS = [(0, 1), (2, 5), (6, 20), (21, 100), (101, np.inf)]


def within_band_auc(y: np.ndarray, p: np.ndarray, fleet: np.ndarray) -> float:
    """The mean AUC of the fleet size groups, weighted by the number of (crash, no crash) pairs."""
    total, weight = 0.0, 0.0
    for low, high in FLEET_BANDS:
        mask = (fleet >= low) & (fleet <= high)
        positives = int(y[mask].sum())
        negatives = int(mask.sum()) - positives
        if positives and negatives:
            total += roc_auc_score(y[mask], p[mask]) * positives * negatives
            weight += positives * negatives
    return total / weight if weight else float("nan")


def evaluate(y, p, fleet) -> dict[str, float]:
    y = np.asarray(y, dtype=int)
    p = np.clip(np.asarray(p, dtype=float), 1e-7, 1 - 1e-7)
    fleet = np.asarray(fleet, dtype=float)
    false_positive, true_positive, _ = roc_curve(y, p)
    top = np.argsort(-p, kind="stable")[: max(1, len(y) // 10)]
    return {
        "roc_auc": float(roc_auc_score(y, p)),
        "within_band_auc": float(within_band_auc(y, p, fleet)),
        "pr_auc": float(average_precision_score(y, p)),
        "ks": float(np.max(true_positive - false_positive)),
        "lift_top_decile": float(y[top].mean() / y.mean()),
        "brier": float(brier_score_loss(y, p)),
        "log_loss": float(log_loss(y, p)),
    }
