"""
train.py - Pipeline training Smart Cart Guard
=============================================
Alur:
  1. Load & validasi data (18 fitur terseleksi)
  2. Stratified train-test split (80:20) tanpa data leakage
  3. Preprocessing (imputasi, scaling, one-hot) dalam ColumnTransformer
  4. Hyperparameter tuning (RandomizedSearchCV + StratifiedKFold 5-fold) untuk
     Logistic Regression (baseline), Random Forest, dan XGBoost
  5. Pilih model terbaik berdasarkan F1 cross-validation
  6. Evaluasi di test set: Accuracy, Precision, Recall, F1, ROC-AUC, confusion matrix
  7. Permutation importance (global) + simpan artefak ke folder models/

Pemakaian:
    python src/train.py                                  # data sintetis default
    python src/train.py --data data/data_nyata.csv --n-iter 40
"""
import argparse
import json
import os
import warnings

# Bungkam peringatan deprecation yang tidak relevan (juga untuk worker paralel)
os.environ.setdefault("PYTHONWARNINGS", "ignore::FutureWarning,ignore::UserWarning")
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)
from datetime import datetime
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from scipy.stats import loguniform, randint, uniform
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import RandomizedSearchCV, StratifiedKFold, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBClassifier

from features import (
    ALL_FEATURES,
    BINARY_FEATURES,
    CATEGORICAL_FEATURES,
    DROPPED_LOW_SIGNAL_FEATURES,
    NUMERIC_FEATURES,
    TARGET,
)

ROOT = Path(__file__).resolve().parents[1]
SEED = 42
TARGET_ACCURACY = 0.85


# ---------------------------------------------------------------------------
# 1. Data
# ---------------------------------------------------------------------------
def load_data(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    missing = [c for c in ALL_FEATURES + [TARGET] if c not in df.columns]
    if missing:
        raise ValueError(f"Kolom berikut tidak ada di dataset: {missing}")
    df = df.dropna(subset=[TARGET]).drop_duplicates()
    df[TARGET] = df[TARGET].astype(int)
    return df


# ---------------------------------------------------------------------------
# 3. Preprocessing
# ---------------------------------------------------------------------------
def build_preprocessor() -> ColumnTransformer:
    numeric = Pipeline([
        ("impute", SimpleImputer(strategy="median")),
        ("scale", StandardScaler()),
    ])
    binary = Pipeline([
        ("impute", SimpleImputer(strategy="most_frequent")),
    ])
    categorical = Pipeline([
        ("impute", SimpleImputer(strategy="most_frequent")),
        (
            "onehot",
            OneHotEncoder(
                categories=list(CATEGORICAL_FEATURES.values()),
                handle_unknown="ignore",
                sparse_output=False,
            ),
        ),
    ])
    return ColumnTransformer([
        ("num", numeric, NUMERIC_FEATURES),
        ("bin", binary, BINARY_FEATURES),
        ("cat", categorical, list(CATEGORICAL_FEATURES)),
    ])


# ---------------------------------------------------------------------------
# 4. Kandidat model + ruang hyperparameter
# ---------------------------------------------------------------------------
def candidate_models(pos_weight: float):
    return {
        "LogisticRegression": (
            LogisticRegression(max_iter=2000, class_weight="balanced"),
            {"clf__C": loguniform(1e-3, 1e2)},
        ),
        "RandomForest": (
            RandomForestClassifier(random_state=SEED, n_jobs=1, class_weight="balanced"),
            {
                "clf__n_estimators": randint(150, 450),
                "clf__max_depth": [None, 8, 12, 18, 24],
                "clf__min_samples_leaf": randint(1, 8),
                "clf__max_features": ["sqrt", "log2", 0.5],
            },
        ),
        "XGBoost": (
            XGBClassifier(
                random_state=SEED,
                n_jobs=1,
                eval_metric="logloss",
                tree_method="hist",
                scale_pos_weight=pos_weight,
            ),
            {
                "clf__n_estimators": randint(200, 750),
                "clf__max_depth": randint(3, 8),
                "clf__learning_rate": loguniform(0.015, 0.2),
                "clf__subsample": uniform(0.65, 0.35),
                "clf__colsample_bytree": uniform(0.55, 0.45),
                "clf__min_child_weight": randint(1, 8),
                "clf__gamma": uniform(0.0, 0.4),
                "clf__reg_alpha": loguniform(1e-3, 2.0),
                "clf__reg_lambda": loguniform(1e-2, 10.0),
            },
        ),
    }


def evaluate(model, X, y) -> dict:
    proba = model.predict_proba(X)[:, 1]
    pred = (proba >= 0.5).astype(int)
    return {
        "accuracy": float(accuracy_score(y, pred)),
        "precision": float(precision_score(y, pred, zero_division=0)),
        "recall": float(recall_score(y, pred, zero_division=0)),
        "f1": float(f1_score(y, pred, zero_division=0)),
        "roc_auc": float(roc_auc_score(y, proba)),
        "confusion_matrix": confusion_matrix(y, pred).tolist(),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=str(ROOT / "data" / "synthetic_sessions.csv"))
    ap.add_argument("--n-iter", type=int, default=35, help="iterasi RandomizedSearch per model")
    ap.add_argument("--test-size", type=float, default=0.2)
    args = ap.parse_args()

    # 1. Load
    df = load_data(Path(args.data))
    X, y = df[ALL_FEATURES], df[TARGET]
    print(f"Data: {len(df)} baris | {len(ALL_FEATURES)} fitur | proporsi impulse = {y.mean():.2%}")

    # 2. Split (stratified agar proporsi kelas sama di train & test)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=args.test_size, stratify=y, random_state=SEED
    )
    pos_weight = (y_train == 0).sum() / max((y_train == 1).sum(), 1)

    # 4. Tuning tiap kandidat
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    results, fitted = {}, {}
    for name, (clf, space) in candidate_models(pos_weight).items():
        pipe = Pipeline([("pre", build_preprocessor()), ("clf", clf)])
        search = RandomizedSearchCV(
            pipe,
            space,
            n_iter=args.n_iter,
            scoring="f1",
            cv=cv,
            random_state=SEED,
            n_jobs=-1,
            refit=True,
        )
        search.fit(X_train, y_train)
        fitted[name] = search.best_estimator_
        test_metrics = evaluate(search.best_estimator_, X_test, y_test)
        results[name] = {
            "cv_f1": float(search.best_score_),
            "best_params": {
                k: (v.item() if hasattr(v, "item") else v)
                for k, v in search.best_params_.items()
            },
            "test": test_metrics,
        }
        print(
            f"[{name:18s}] CV-F1={search.best_score_:.4f} | "
            f"Test Acc={test_metrics['accuracy']:.4f} F1={test_metrics['f1']:.4f} "
            f"AUC={test_metrics['roc_auc']:.4f}",
            flush=True,
        )

    # 5. Pilih model terbaik berdasarkan CV F1 (bukan test set -> hindari data leakage)
    best_name = max(results, key=lambda k: results[k]["cv_f1"])
    best_model = fitted[best_name]
    m = results[best_name]["test"]

    # 6. Laporan evaluasi
    print("\n" + "=" * 60)
    print(f"MODEL TERBAIK: {best_name}")
    print("=" * 60)
    for k in ["accuracy", "precision", "recall", "f1", "roc_auc"]:
        print(f"{k:10s}: {m[k]:.4f}")
    print("Confusion matrix [[TN, FP], [FN, TP]]:", m["confusion_matrix"])
    print(
        classification_report(
            y_test,
            best_model.predict(X_test),
            target_names=["Tidak impulsif", "Impulsif"],
        )
    )
    status = "TERCAPAI" if m["accuracy"] >= TARGET_ACCURACY else "BELUM tercapai"
    print(f"Target akurasi >= {TARGET_ACCURACY:.0%}: {status}")

    # 7. Permutation importance pada test set (level fitur asli, model-agnostic)
    pi = permutation_importance(
        best_model, X_test, y_test, scoring="f1", n_repeats=10, random_state=SEED, n_jobs=-1
    )
    fi = (
        pd.DataFrame({
            "feature": ALL_FEATURES,
            "importance_mean": pi.importances_mean,
            "importance_std": pi.importances_std,
        })
        .sort_values("importance_mean", ascending=False)
    )
    print("\nTop-10 permutation importance:\n", fi.head(10).to_string(index=False))

    # Simpan artefak
    out = ROOT / "models"
    out.mkdir(exist_ok=True)
    background = {
        c: (float(X_train[c].median()) if c in NUMERIC_FEATURES + BINARY_FEATURES else X_train[c].mode()[0])
        for c in ALL_FEATURES
    }
    joblib.dump(
        {"model": best_model, "model_name": best_name, "background": background, "features": ALL_FEATURES},
        out / "model.joblib",
    )
    fi.to_csv(out / "feature_importance.csv", index=False)
    with open(out / "metrics.json", "w", encoding="utf-8") as f:
        json.dump(
            {
                "trained_at": datetime.now().isoformat(timespec="seconds"),
                "data": str(args.data),
                "n_rows": len(df),
                "n_features": len(ALL_FEATURES),
                "dropped_features": DROPPED_LOW_SIGNAL_FEATURES,
                "best_model": best_name,
                "results": results,
            },
            f,
            indent=2,
            default=str,
        )
    print(f"\nArtefak disimpan di {out}")


if __name__ == "__main__":
    main()
