"""Classification metrics and configurable quality-gate checks."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
import math

import numpy as np
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score


def classification_metrics(
    y_true: Sequence[object], y_pred: Sequence[object]
) -> dict[str, float]:
    """Return accuracy, precision, recall, and F1 for classification labels."""
    actual = np.asarray(y_true)
    predicted = np.asarray(y_pred)
    if actual.ndim != 1 or predicted.ndim != 1:
        raise ValueError("y_true and y_pred must be one-dimensional")
    if actual.size == 0:
        raise ValueError("y_true and y_pred must not be empty")
    if actual.size != predicted.size:
        raise ValueError("y_true and y_pred must have the same number of items")

    return {
        "accuracy": float(accuracy_score(actual, predicted)),
        "precision": float(precision_score(actual, predicted, average="weighted", zero_division=0)),
        "recall": float(recall_score(actual, predicted, average="weighted", zero_division=0)),
        "f1": float(f1_score(actual, predicted, average="weighted", zero_division=0)),
    }


def check_quality_gates(
    metrics: Mapping[str, float], thresholds: Mapping[str, float]
) -> dict[str, bool]:
    """Return whether each metric meets its inclusive minimum threshold."""
    results: dict[str, bool] = {}
    for name, threshold in thresholds.items():
        if name not in metrics:
            raise ValueError(f"No value provided for metric '{name}'")
        threshold_value = float(threshold)
        metric_value = float(metrics[name])
        if not math.isfinite(threshold_value) or not 0 <= threshold_value <= 1:
            raise ValueError(f"Threshold for '{name}' must be between 0 and 1")
        if not math.isfinite(metric_value) or not 0 <= metric_value <= 1:
            raise ValueError(f"Metric '{name}' must be finite and between 0 and 1")
        results[name] = metric_value >= threshold_value
    return results
