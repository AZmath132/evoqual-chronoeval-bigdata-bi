import pytest

from chronoeval.metrics_engine import check_quality_gates, classification_metrics


def test_classification_metrics_and_quality_gates():
    metrics = classification_metrics([0, 1, 1], [0, 1, 0])

    assert metrics["accuracy"] == pytest.approx(2 / 3)
    assert metrics["f1"] == pytest.approx(2 / 3)
    assert check_quality_gates(metrics, {"accuracy": 0.66, "f1": 2 / 3}) == {
        "accuracy": True,
        "f1": True,
    }
    assert check_quality_gates(metrics, {"accuracy": 0.9}) == {"accuracy": False}


def test_metrics_reject_empty_or_mismatched_labels():
    with pytest.raises(ValueError, match="must not be empty"):
        classification_metrics([], [])
    with pytest.raises(ValueError, match="same number"):
        classification_metrics([1], [1, 0])
    with pytest.raises(ValueError, match="one-dimensional"):
        classification_metrics([[1]], [[1]])


def test_quality_gate_rejects_missing_metric_and_invalid_threshold():
    with pytest.raises(ValueError, match="No value provided"):
        check_quality_gates({}, {"accuracy": 0.8})
    with pytest.raises(ValueError, match="between 0 and 1"):
        check_quality_gates({"accuracy": 0.9}, {"accuracy": 1.1})
    with pytest.raises(ValueError, match="finite and between 0 and 1"):
        check_quality_gates({"accuracy": float("nan")}, {"accuracy": 0.8})
    with pytest.raises(ValueError, match="finite and between 0 and 1"):
        check_quality_gates({"accuracy": 1.1}, {"accuracy": 0.8})
