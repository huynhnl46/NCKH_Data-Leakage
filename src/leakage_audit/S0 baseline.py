<<<<<<< HEAD
"""Pipeline chuẩn S0 (baseline sạch) và ghi nhận chỉ số.

Quy tắc S0: loại biến không hợp lệ -> khử trùng lặp -> chia tập TRƯỚC ->
fit tiền xử lý CHỈ trên train -> huấn luyện -> đánh giá trên test -> ghi bản ghi.
"""
from __future__ import annotations

import json
import platform
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
import yaml
from scipy import stats
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, f1_score, precision_score,
                             recall_score, roc_auc_score)
from sklearn.model_selection import GroupShuffleSplit, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

AUDIT_COLS = ["audit_preprocessing", "audit_duplicates", "audit_feature", "audit_group"]
METRIC_COLS = ["accuracy", "precision", "recall", "f1", "roc_auc"]


# ---------- cấu hình ----------
def _deep_merge(base: dict, over: dict) -> dict:
    out = dict(base)
    for k, v in over.items():
        out[k] = _deep_merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def load_config(path: str | Path) -> dict:
    """Đọc file kịch bản; nạp các file trong `defaults` (cùng thư mục) rồi ghi đè bằng chính file đó."""
    path = Path(path)
    with open(path, encoding="utf-8") as f:
        cfg = yaml.safe_load(f) or {}
    merged: dict = {}
    for name in cfg.pop("defaults", []):
        merged = _deep_merge(merged, load_config(path.parent / name))
    return _deep_merge(merged, cfg)


# ---------- dữ liệu ----------
def prepare_data(df: pd.DataFrame, ds: dict) -> tuple[pd.DataFrame, pd.Series, pd.Series | None]:
    """Loại cột không hợp lệ, khử trùng lặp, tách X, y, groups."""
    target, group_col = ds["target"], ds.get("group_col")
    df = df.drop(columns=ds.get("drop_cols", []), errors="ignore")
    # Khử trùng lặp toàn dòng TRƯỚC khi chia tập (S0: không có bản ghi trùng giữa train/test)
    df = df.drop_duplicates().reset_index(drop=True)
    groups = df[group_col] if group_col else None
    y = df[target]
    # Group ID chỉ dùng để chia nhóm, không đưa vào đặc trưng
    X = df.drop(columns=[c for c in [target, group_col] if c])
    return X, y, groups


def split_data(X, y, groups, test_size: float, seed: int):
    """Có Group ID -> GroupShuffleSplit; không có -> stratified split."""
    if groups is not None:
        gss = GroupShuffleSplit(n_splits=1, test_size=test_size, random_state=seed)
        tr, te = next(gss.split(X, y, groups))
        split_type = "group"
    else:
        idx = np.arange(len(X))
        tr, te = train_test_split(idx, test_size=test_size, random_state=seed, stratify=y)
        split_type = "stratified"
    return tr, te, split_type


def verify_split(X, y, groups, tr, te) -> None:
    """Kiểm tra nhanh S0 thật sự sạch (không phụ thuộc leakage_audit)."""
    assert len(set(tr) & set(te)) == 0, "Chỉ số train/test giao nhau"
    h = pd.util.hash_pandas_object(X.assign(__y=y).astype(str), index=False)  # băm cả dòng gồm nhãn
    assert not (set(h.iloc[tr]) & set(h.iloc[te])), "Có bản ghi đặc trưng trùng giữa train và test"
    if groups is not None:
        assert not (set(groups.iloc[tr]) & set(groups.iloc[te])), "Group ID giao nhau giữa train/test"


# ---------- mô hình ----------
def build_pipeline(X: pd.DataFrame, model_name: str, model_params: dict, seed: int) -> Pipeline:
    num = X.select_dtypes(include="number").columns.tolist()
    cat = [c for c in X.columns if c not in num]
    pre = ColumnTransformer([
        ("num", Pipeline([("imp", SimpleImputer(strategy="median")),
                          ("sc", StandardScaler())]), num),
        ("cat", Pipeline([("imp", SimpleImputer(strategy="most_frequent")),
                          ("oh", OneHotEncoder(handle_unknown="ignore"))]), cat),
    ])
    if model_name == "logistic_regression":
        clf = LogisticRegression(random_state=seed, **model_params)
    elif model_name == "random_forest":
        clf = RandomForestClassifier(random_state=seed, **model_params)
    else:
        raise ValueError(f"Mô hình không hỗ trợ: {model_name}")
    # Tiền xử lý nằm TRONG pipeline -> chỉ fit trên train
    return Pipeline([("pre", pre), ("clf", clf)])


# ---------- chỉ số ----------
def compute_metrics(pipe: Pipeline, X_te, y_te, average: str) -> dict:
    y_pred = pipe.predict(X_te)
    proba = pipe.predict_proba(X_te)
    classes = pipe.named_steps["clf"].classes_
    avg = "binary" if len(classes) == 2 else average
    kw = dict(average=avg, zero_division=0)
    if avg == "binary":
        kw["pos_label"] = classes[1]
        auc = roc_auc_score(y_te, proba[:, 1])
    else:
        auc = roc_auc_score(y_te, proba, multi_class="ovr", average="macro", labels=classes)
    return {
        "accuracy": accuracy_score(y_te, y_pred),
        "precision": precision_score(y_te, y_pred, **kw),
        "recall": recall_score(y_te, y_pred, **kw),
        "f1": f1_score(y_te, y_pred, **kw),
        "roc_auc": auc,
    }


# ---------- audit (móc nối leakage_audit khi đã có) ----------
def run_audit(**ctx) -> dict:
    try:
        from leakage_audit import audit  # type: ignore
        res = audit(**ctx)
        return {k: res.get(k, "NOT_RUN") for k in AUDIT_COLS}
    except Exception:
        return {k: "NOT_RUN" for k in AUDIT_COLS}


# ---------- môi trường ----------
def _git_commit() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"],
                                       stderr=subprocess.DEVNULL, text=True).strip()
    except Exception:
        return "unknown"


def env_info() -> dict:
    return {"python": platform.python_version(), "sklearn": sklearn.__version__,
            "pandas": pd.__version__, "numpy": np.__version__, "git_commit": _git_commit()}


# ---------- 1 lượt chạy ----------
def run_one(df, ds_name, ds, model_name, model_params, seed, cfg, runs_dir: Path) -> dict:
    X, y, groups = prepare_data(df, ds)
    tr, te, split_type = split_data(X, y, groups, cfg["test_size"], seed)
    verify_split(X, y, groups, tr, te)

    t0 = time.perf_counter()
    pipe = build_pipeline(X, model_name, model_params, seed)
    pipe.fit(X.iloc[tr], y.iloc[tr])
    metrics = compute_metrics(pipe, X.iloc[te], y.iloc[te], cfg["average"])
    runtime = time.perf_counter() - t0

    record = {
        "run_id": f"{cfg['scenario']}_{ds_name}_{model_name}_seed{seed}",
        "scenario": cfg["scenario"], "dataset": ds_name, "model": model_name, "seed": seed,
        "split_type": split_type, "n_train": len(tr), "n_test": len(te),
        **metrics, "runtime_s": round(runtime, 4),
        **run_audit(X_train=X.iloc[tr], X_test=X.iloc[te], y_train=y.iloc[tr],
                    y_test=y.iloc[te], groups=groups, pipeline=pipe),
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        **env_info(),
    }
    out = runs_dir / ds_name / model_name / f"seed_{seed}"
    out.mkdir(parents=True, exist_ok=True)
    (out / "metrics.json").write_text(json.dumps(record, ensure_ascii=False, indent=2, default=float),
                                      encoding="utf-8")
    (out / "config_snapshot.json").write_text(
        json.dumps({"dataset": ds, "model_params": model_params, "seed": seed,
                    "test_size": cfg["test_size"], "average": cfg["average"]},
                   ensure_ascii=False, indent=2), encoding="utf-8")
    return record


# ---------- tổng hợp ----------
def summarize(runs: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (ds, model), g in runs.groupby(["dataset", "model"]):
        row = {"dataset": ds, "model": model, "n_runs": len(g)}
        for m in METRIC_COLS:
            v = g[m].to_numpy(float)
            mean, sd = v.mean(), v.std(ddof=1) if len(v) > 1 else 0.0
            h = stats.t.ppf(0.975, len(v) - 1) * sd / np.sqrt(len(v)) if len(v) > 1 else 0.0
            row.update({f"{m}_mean": mean, f"{m}_std": sd,
                        f"{m}_ci95_low": mean - h, f"{m}_ci95_high": mean + h})
        rows.append(row)
    return pd.DataFrame(rows)


def quality_check(runs: pd.DataFrame, expected_n: int, seeds: list[int]) -> list[str]:
    problems = []
    if len(runs) != expected_n:
        problems.append(f"Số lượt chạy {len(runs)} khác kỳ vọng {expected_n}")
    if runs[METRIC_COLS].isna().any().any():
        problems.append("Có giá trị NaN trong chỉ số")
    if set(runs["seed"].unique()) != set(seeds):
        problems.append("Danh sách seed không khớp cấu hình")
    if runs["run_id"].duplicated().any():
        problems.append("Có run_id trùng")
    return problems


def run_all(cfg: dict, root: Path = Path(".")) -> tuple[pd.DataFrame, pd.DataFrame, list[str]]:
    runs_dir = root / cfg["output"]["runs_dir"]
    res_dir = root / cfg["output"]["results_dir"]
    res_dir.mkdir(parents=True, exist_ok=True)
    records, missing = [], []
    for ds_name, ds in cfg["datasets"].items():
        path = root / ds["path"]
        if not path.exists():
            print(f"[BỎ QUA] {ds_name}: không thấy {path}")
            missing.append(ds_name)
            continue
        df = pd.read_csv(path)
        for model_name, params in cfg["models"].items():
            for seed in cfg["seeds"]:
                rec = run_one(df, ds_name, ds, model_name, params, seed, cfg, runs_dir)
                records.append(rec)
                print(f"{rec['run_id']}: acc={rec['accuracy']:.3f} f1={rec['f1']:.3f} auc={rec['roc_auc']:.3f}")
    runs = pd.DataFrame(records)
    if runs.empty:
        return runs, runs, ["Không có lượt chạy nào"]
    n_ds = runs["dataset"].nunique()
    problems = quality_check(runs, n_ds * len(cfg["models"]) * len(cfg["seeds"]), cfg["seeds"])
    problems += [f"Thiếu dataset: {m}" for m in missing]
    summary = summarize(runs)
    runs.to_csv(res_dir / "s0_runs.csv", index=False, encoding="utf-8")
    summary.to_csv(res_dir / "table_s0_baseline.csv", index=False, encoding="utf-8")

"""Pipeline chuẩn S0 (baseline sạch) và ghi nhận chỉ số.

Quy tắc S0: loại biến không hợp lệ -> khử trùng lặp -> chia tập TRƯỚC ->
fit tiền xử lý CHỈ trên train -> huấn luyện -> đánh giá trên test -> ghi bản ghi.
"""
from __future__ import annotations

import json
import platform
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
import yaml
from scipy import stats
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, f1_score, precision_score,
                             recall_score, roc_auc_score)
from sklearn.model_selection import GroupShuffleSplit, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

AUDIT_COLS = ["audit_preprocessing", "audit_duplicates", "audit_feature", "audit_group"]
METRIC_COLS = ["accuracy", "precision", "recall", "f1", "roc_auc"]


# ---------- cấu hình ----------
def _deep_merge(base: dict, over: dict) -> dict:
    out = dict(base)
    for k, v in over.items():
        out[k] = _deep_merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def load_config(path: str | Path) -> dict:
    """Đọc file kịch bản; nạp các file trong `defaults` (cùng thư mục) rồi ghi đè bằng chính file đó."""
    path = Path(path)
    with open(path, encoding="utf-8") as f:
        cfg = yaml.safe_load(f) or {}
    merged: dict = {}
    for name in cfg.pop("defaults", []):
        merged = _deep_merge(merged, load_config(path.parent / name))
    return _deep_merge(merged, cfg)


# ---------- dữ liệu ----------
def prepare_data(df: pd.DataFrame, ds: dict) -> tuple[pd.DataFrame, pd.Series, pd.Series | None]:
    """Loại cột không hợp lệ, khử trùng lặp, tách X, y, groups."""
    target, group_col = ds["target"], ds.get("group_col")
    df = df.drop(columns=ds.get("drop_cols", []), errors="ignore")
    # Khử trùng lặp toàn dòng TRƯỚC khi chia tập (S0: không có bản ghi trùng giữa train/test)
    df = df.drop_duplicates().reset_index(drop=True)
    groups = df[group_col] if group_col else None
    y = df[target]
    # Group ID chỉ dùng để chia nhóm, không đưa vào đặc trưng
    X = df.drop(columns=[c for c in [target, group_col] if c])
    return X, y, groups


def split_data(X, y, groups, test_size: float, seed: int):
    """Có Group ID -> GroupShuffleSplit; không có -> stratified split."""
    if groups is not None:
        gss = GroupShuffleSplit(n_splits=1, test_size=test_size, random_state=seed)
        tr, te = next(gss.split(X, y, groups))
        split_type = "group"
    else:
        idx = np.arange(len(X))
        tr, te = train_test_split(idx, test_size=test_size, random_state=seed, stratify=y)
        split_type = "stratified"
    return tr, te, split_type


def verify_split(X, y, groups, tr, te) -> None:
    """Kiểm tra nhanh S0 thật sự sạch (không phụ thuộc leakage_audit)."""
    assert len(set(tr) & set(te)) == 0, "Chỉ số train/test giao nhau"
    h = pd.util.hash_pandas_object(X.assign(__y=y).astype(str), index=False)  # băm cả dòng gồm nhãn
    assert not (set(h.iloc[tr]) & set(h.iloc[te])), "Có bản ghi đặc trưng trùng giữa train và test"
    if groups is not None:
        assert not (set(groups.iloc[tr]) & set(groups.iloc[te])), "Group ID giao nhau giữa train/test"


# ---------- mô hình ----------
def build_pipeline(X: pd.DataFrame, model_name: str, model_params: dict, seed: int) -> Pipeline:
    num = X.select_dtypes(include="number").columns.tolist()
    cat = [c for c in X.columns if c not in num]
    pre = ColumnTransformer([
        ("num", Pipeline([("imp", SimpleImputer(strategy="median")),
                          ("sc", StandardScaler())]), num),
        ("cat", Pipeline([("imp", SimpleImputer(strategy="most_frequent")),
                          ("oh", OneHotEncoder(handle_unknown="ignore"))]), cat),
    ])
    if model_name == "logistic_regression":
        clf = LogisticRegression(random_state=seed, **model_params)
    elif model_name == "random_forest":
        clf = RandomForestClassifier(random_state=seed, **model_params)
    else:
        raise ValueError(f"Mô hình không hỗ trợ: {model_name}")
    # Tiền xử lý nằm TRONG pipeline -> chỉ fit trên train
    return Pipeline([("pre", pre), ("clf", clf)])


# ---------- chỉ số ----------
def compute_metrics(pipe: Pipeline, X_te, y_te, average: str) -> dict:
    y_pred = pipe.predict(X_te)
    proba = pipe.predict_proba(X_te)
    classes = pipe.named_steps["clf"].classes_
    avg = "binary" if len(classes) == 2 else average
    kw = dict(average=avg, zero_division=0)
    if avg == "binary":
        kw["pos_label"] = classes[1]
        auc = roc_auc_score(y_te, proba[:, 1])
    else:
        auc = roc_auc_score(y_te, proba, multi_class="ovr", average="macro", labels=classes)
    return {
        "accuracy": accuracy_score(y_te, y_pred),
        "precision": precision_score(y_te, y_pred, **kw),
        "recall": recall_score(y_te, y_pred, **kw),
        "f1": f1_score(y_te, y_pred, **kw),
        "roc_auc": auc,
    }


# ---------- audit (móc nối leakage_audit khi đã có) ----------
def run_audit(**ctx) -> dict:
    try:
        from leakage_audit import audit  # type: ignore
        res = audit(**ctx)
        return {k: res.get(k, "NOT_RUN") for k in AUDIT_COLS}
    except Exception:
        return {k: "NOT_RUN" for k in AUDIT_COLS}


# ---------- môi trường ----------
def _git_commit() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"],
                                       stderr=subprocess.DEVNULL, text=True).strip()
    except Exception:
        return "unknown"


def env_info() -> dict:
    return {"python": platform.python_version(), "sklearn": sklearn.__version__,
            "pandas": pd.__version__, "numpy": np.__version__, "git_commit": _git_commit()}


# ---------- 1 lượt chạy ----------
def run_one(df, ds_name, ds, model_name, model_params, seed, cfg, runs_dir: Path) -> dict:
    X, y, groups = prepare_data(df, ds)
    tr, te, split_type = split_data(X, y, groups, cfg["test_size"], seed)
    verify_split(X, y, groups, tr, te)

    t0 = time.perf_counter()
    pipe = build_pipeline(X, model_name, model_params, seed)
    pipe.fit(X.iloc[tr], y.iloc[tr])
    metrics = compute_metrics(pipe, X.iloc[te], y.iloc[te], cfg["average"])
    runtime = time.perf_counter() - t0

    record = {
        "run_id": f"{cfg['scenario']}_{ds_name}_{model_name}_seed{seed}",
        "scenario": cfg["scenario"], "dataset": ds_name, "model": model_name, "seed": seed,
        "split_type": split_type, "n_train": len(tr), "n_test": len(te),
        **metrics, "runtime_s": round(runtime, 4),
        **run_audit(X_train=X.iloc[tr], X_test=X.iloc[te], y_train=y.iloc[tr],
                    y_test=y.iloc[te], groups=groups, pipeline=pipe),
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        **env_info(),
    }
    out = runs_dir / ds_name / model_name / f"seed_{seed}"
    out.mkdir(parents=True, exist_ok=True)
    (out / "metrics.json").write_text(json.dumps(record, ensure_ascii=False, indent=2, default=float),
                                      encoding="utf-8")
    (out / "config_snapshot.json").write_text(
        json.dumps({"dataset": ds, "model_params": model_params, "seed": seed,
                    "test_size": cfg["test_size"], "average": cfg["average"]},
                   ensure_ascii=False, indent=2), encoding="utf-8")
    return record


# ---------- tổng hợp ----------
def summarize(runs: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (ds, model), g in runs.groupby(["dataset", "model"]):
        row = {"dataset": ds, "model": model, "n_runs": len(g)}
        for m in METRIC_COLS:
            v = g[m].to_numpy(float)
            mean, sd = v.mean(), v.std(ddof=1) if len(v) > 1 else 0.0
            h = stats.t.ppf(0.975, len(v) - 1) * sd / np.sqrt(len(v)) if len(v) > 1 else 0.0
            row.update({f"{m}_mean": mean, f"{m}_std": sd,
                        f"{m}_ci95_low": mean - h, f"{m}_ci95_high": mean + h})
        rows.append(row)
    return pd.DataFrame(rows)


def quality_check(runs: pd.DataFrame, expected_n: int, seeds: list[int]) -> list[str]:
    problems = []
    if len(runs) != expected_n:
        problems.append(f"Số lượt chạy {len(runs)} khác kỳ vọng {expected_n}")
    if runs[METRIC_COLS].isna().any().any():
        problems.append("Có giá trị NaN trong chỉ số")
    if set(runs["seed"].unique()) != set(seeds):
        problems.append("Danh sách seed không khớp cấu hình")
    if runs["run_id"].duplicated().any():
        problems.append("Có run_id trùng")
    return problems


def run_all(cfg: dict, root: Path = Path(".")) -> tuple[pd.DataFrame, pd.DataFrame, list[str]]:
    runs_dir = root / cfg["output"]["runs_dir"]
    res_dir = root / cfg["output"]["results_dir"]
    res_dir.mkdir(parents=True, exist_ok=True)
    records, missing = [], []
    for ds_name, ds in cfg["datasets"].items():
        path = root / ds["path"]
        if not path.exists():
            print(f"[BỎ QUA] {ds_name}: không thấy {path}")
            missing.append(ds_name)
            continue
        df = pd.read_csv(path)
        for model_name, params in cfg["models"].items():
            for seed in cfg["seeds"]:
                rec = run_one(df, ds_name, ds, model_name, params, seed, cfg, runs_dir)
                records.append(rec)
                print(f"{rec['run_id']}: acc={rec['accuracy']:.3f} f1={rec['f1']:.3f} auc={rec['roc_auc']:.3f}")
    runs = pd.DataFrame(records)
    if runs.empty:
        return runs, runs, ["Không có lượt chạy nào"]
    n_ds = runs["dataset"].nunique()
    problems = quality_check(runs, n_ds * len(cfg["models"]) * len(cfg["seeds"]), cfg["seeds"])
    problems += [f"Thiếu dataset: {m}" for m in missing]
    summary = summarize(runs)
    runs.to_csv(res_dir / "s0_runs.csv", index=False, encoding="utf-8")
    summary.to_csv(res_dir / "table_s0_baseline.csv", index=False, encoding="utf-8")
>>>>>>> b63aeaf2a27097fae6a681d830938dbf892c234c
    return runs, summary, problems
