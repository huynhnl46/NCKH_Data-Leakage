from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import leakage_audit.S0_baseline as s0


def make_df(n=300, multiclass=False, seed=0):
    rng = np.random.default_rng(seed)
    df = pd.DataFrame({
        "student_id": rng.integers(0, 60, n),
        "x1": rng.normal(size=n), "x2": rng.normal(size=n),
        "cat": rng.choice(list("abc"), n),
    })
    df.loc[::17, "x1"] = np.nan
    score = df["x2"].fillna(0) + rng.normal(scale=0.5, size=n)
    df["y"] = pd.qcut(score, 3, labels=False) if multiclass else (score > 0).astype(int)
    return df


def ds(group=None):
    return {"target": "y", "group_col": group, "drop_cols": []}


def test_dedup_and_no_group_in_features():
    df = pd.concat([make_df(), make_df().iloc[:20]])
    X, y, g = s0.prepare_data(df, ds("student_id"))
    assert "student_id" not in X.columns and len(X) == len(df.drop_duplicates())
    assert g is not None


@pytest.mark.parametrize("group", [None, "student_id"])
def test_split_is_clean(group):
    X, y, g = s0.prepare_data(make_df(), ds(group))
    tr, te, kind = s0.split_data(X, y, g, 0.2, seed=1)
    s0.verify_split(X, y, g, tr, te)
    assert kind == ("group" if group else "stratified")


def test_group_overlap_detected():
    X, y, g = s0.prepare_data(make_df(), ds("student_id"))
    idx = np.arange(len(X))
    with pytest.raises(AssertionError):
        s0.verify_split(X, y, g, idx[: len(idx) // 2], idx[len(idx) // 2:])


@pytest.mark.parametrize("multiclass", [False, True])
def test_run_all_end_to_end(tmp_path, multiclass):
    make_df(multiclass=multiclass).to_csv(tmp_path / "d.csv", index=False)
    cfg = {"scenario": "S0", "seeds": [0, 1, 2], "test_size": 0.2, "average": "macro",
           "output": {"runs_dir": "runs/S0", "results_dir": "results"},
           "models": {"logistic_regression": {"max_iter": 500},
                      "random_forest": {"n_estimators": 20}},
           "datasets": {"toy": {"path": "d.csv", "target": "y",
                                "group_col": "student_id", "drop_cols": []}}}
    runs, summary, problems = s0.run_all(cfg, tmp_path)
    assert problems == [] and len(runs) == 6 and len(summary) == 2
    assert (tmp_path / "results" / "s0_runs.csv").exists()
    assert (tmp_path / "runs/S0/toy/random_forest/seed_2/metrics.json").exists()
    assert runs[s0.METRIC_COLS].notna().all().all()


def test_reproducible(tmp_path):
    df = make_df()
    cfg = {"scenario": "S0", "test_size": 0.2, "average": "macro"}
    a = s0.run_one(df, "t", ds(), "random_forest", {"n_estimators": 20}, 3, cfg, tmp_path)
    b = s0.run_one(df, "t", ds(), "random_forest", {"n_estimators": 20}, 3, cfg, tmp_path)
    assert all(a[m] == b[m] for m in s0.METRIC_COLS)


def test_load_config_merges_defaults():
    cfg = s0.load_config(Path(__file__).resolve().parents[1] / "configs" / "s0.yaml")
    assert cfg["scenario"] == "S0" and len(cfg["seeds"]) == 10
    assert set(cfg["models"]) == {"logistic_regression", "random_forest"}
    assert cfg["output"]["runs_dir"] == "runs/S0" and cfg["output"]["results_dir"] == "reports/tables"
    assert "defaults" not in cfg