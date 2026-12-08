import pytest

from leakage_audit.metrics import evaluate_model


def test_perfect_prediction():
    result = evaluate_model([0, 1, 1, 0], [0, 1, 1, 0])
    assert result == {"accuracy": 1.0, "precision": 1.0, "recall": 1.0, "f1": 1.0}


def test_known_values():
    # TP=1, FP=1, FN=1, TN=1
    result = evaluate_model([1, 1, 0, 0], [1, 0, 1, 0])
    assert result["accuracy"] == pytest.approx(0.5)
    assert result["precision"] == pytest.approx(0.5)
    assert result["recall"] == pytest.approx(0.5)
    assert result["f1"] == pytest.approx(0.5)


def test_no_positive_prediction_does_not_crash():
    result = evaluate_model([1, 1, 0], [0, 0, 0])
    assert result["precision"] == 0.0
    assert result["recall"] == 0.0


@pytest.mark.skip(reason="ROC-AUC chưa có trong metrics.py (đề cương dùng ROC-AUC)")
def test_roc_auc_available():
    raise AssertionError("TODO: thêm roc_auc vào evaluate_model rồi bỏ skip")
