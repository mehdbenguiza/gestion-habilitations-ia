# scripts/evaluate_model.py
"""
Évaluation reproductible du classifieur XGBoost.

Entraîne XGBoost avec les mêmes réglages et le même découpage que
scripts/compare_models.py, puis MESURE les résultats sur le jeu de test.
Aucune valeur n'est saisie à la main : tout est calculé à partir de
data/training_dataset.csv. Les modèles de production (.pkl) ne sont pas touchés.

Sorties, dans docs/results/ à la racine du dépôt :
  - metrics.json
  - confusion_matrix.png
  - roc_curve.png
  - shap_importance.png

Usage :
    cd Backend
    python scripts/evaluate_model.py
"""

import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shap
from sklearn.metrics import (
    accuracy_score, auc, classification_report, confusion_matrix, f1_score, roc_curve,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from xgboost import XGBClassifier

BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BACKEND_DIR)

from app.services.feature_extractor import FeatureExtractor  # noqa: E402

CSV_PATH = os.path.join(BACKEND_DIR, "data", "training_dataset.csv")
OUT_DIR = os.path.join(os.path.dirname(BACKEND_DIR), "docs", "results")
# Ordre alphabétique, comme le LabelEncoder de compare_models.py : l'ordre des
# classes influence le tirage du jeu de test, donc les résultats.
CLASSES = ["BASE", "CRITICAL", "SENSITIVE"]
COLORS = {"BASE": "#1E3A8A", "SENSITIVE": "#B45309", "CRITICAL": "#B91C1C"}
SEED = 42


def build_model():
    return XGBClassifier(
        n_estimators=200, learning_rate=0.08, max_depth=6,
        subsample=0.8, colsample_bytree=0.8,
        eval_metric="mlogloss", random_state=SEED, verbosity=0,
    )


def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, name), dpi=130)
    plt.close(fig)


def plot_confusion(cm):
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.imshow(cm, cmap="Blues")
    for i in range(len(CLASSES)):
        for j in range(len(CLASSES)):
            ax.text(j, i, cm[i, j], ha="center", va="center", fontsize=14,
                    color="white" if cm[i, j] > cm.max() / 2 else "black")
    ax.set_xticks(range(len(CLASSES)), CLASSES)
    ax.set_yticks(range(len(CLASSES)), CLASSES)
    ax.set_xlabel("Classe prédite")
    ax.set_ylabel("Classe réelle")
    ax.set_title(f"XGBoost : matrice de confusion ({cm.sum()} demandes de test)")
    save(fig, "confusion_matrix.png")


def plot_roc(y_test, proba):
    fig, ax = plt.subplots(figsize=(6, 5))
    scores = {}
    for k, name in enumerate(CLASSES):
        fpr, tpr, _ = roc_curve(y_test == k, proba[:, k])
        scores[name] = auc(fpr, tpr)
        ax.plot(fpr, tpr, color=COLORS[name], lw=2, label=f"{name} (AUC = {scores[name]:.3f})")
    ax.plot([0, 1], [0, 1], color="#9CA3AF", ls=":", label="Hasard")
    ax.set_xlabel("Taux de faux positifs")
    ax.set_ylabel("Taux de vrais positifs")
    ax.set_title("XGBoost : courbes ROC (une classe contre les autres)")
    ax.legend(loc="lower right")
    save(fig, "roc_curve.png")
    return scores


def plot_shap(model, X_test):
    values = np.abs(shap.TreeExplainer(model)(X_test).values)  # (demandes, variables, classes)
    importance = pd.Series(values.mean(axis=(0, 2)), index=X_test.columns).sort_values()
    top = importance.tail(10)
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.barh(top.index, top.values, color="#1E3A8A")
    ax.set_xlabel("Valeur SHAP moyenne, en valeur absolue")
    ax.set_title("XGBoost : les 10 variables les plus influentes")
    save(fig, "shap_importance.png")
    return top[::-1]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    df = pd.read_csv(CSV_PATH)
    y = df["label"].map({name: k for k, name in enumerate(CLASSES)}).to_numpy()
    extractor = FeatureExtractor()
    extractor.fit(df)
    X = extractor.transform(df)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=SEED, stratify=y)
    model = build_model().fit(X_train, y_train)
    proba = model.predict_proba(X_test)
    pred = proba.argmax(axis=1)

    cm = confusion_matrix(y_test, pred)
    plot_confusion(cm)
    auc_scores = plot_roc(y_test, proba)
    top = plot_shap(model, X_test)
    folds = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    cv = cross_val_score(build_model(), X, y, cv=folds, scoring="accuracy")
    # Les données générées contiennent des demandes identiques : on mesure aussi
    # l'exactitude sans celles qui ont un double dans le jeu d'entraînement.
    seen = set(map(tuple, X_train.to_numpy()))
    unseen = np.array([tuple(row) not in seen for row in X_test.to_numpy()])
    per_class = classification_report(y_test, pred, target_names=CLASSES, output_dict=True)

    metrics = {
        "dataset": "synthetic",
        "train_size": len(y_train),
        "test_size": len(y_test),
        "accuracy": round(accuracy_score(y_test, pred), 4),
        "accuracy_without_duplicates": round(accuracy_score(y_test[unseen], pred[unseen]), 4),
        "test_duplicates_in_train": int((~unseen).sum()),
        "f1_macro": round(f1_score(y_test, pred, average="macro"), 4),
        "auc_macro": round(float(np.mean(list(auc_scores.values()))), 4),
        "cv_5_fold_accuracy": {"mean": round(cv.mean(), 4), "std": round(cv.std(), 4)},
        "auc_per_class": {k: round(float(v), 4) for k, v in auc_scores.items()},
        "recall_per_class": {k: round(per_class[k]["recall"], 4) for k in CLASSES},
        "confusion_matrix": {"classes": CLASSES, "rows_true_cols_pred": cm.tolist()},
        "top_features": {k: round(float(v), 4) for k, v in top.items()},
    }
    with open(os.path.join(OUT_DIR, "metrics.json"), "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
