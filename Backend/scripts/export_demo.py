"""Export four synthetic examples and local SHAP values for the offline demo."""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import shap

from scripts.evaluate_model import CSV_PATH, CLASSES, build_model
from scripts.grouped_evaluation import INPUTS, partitions, encode


def main():
    frame = pd.read_csv(CSV_PATH)
    labels = frame.label.map(CLASSES.index).to_numpy()
    train, test = next(partitions(frame, labels))
    x, valid, y, expected = encode(frame, labels, train, test)
    model = build_model().fit(x, y)
    probabilities = model.predict_proba(valid)
    pred = probabilities.argmax(axis=1)
    candidates = [(pred == c) & (expected == c) for c in (1, 2, 0)]
    candidates.append((pred != expected) & (expected == 1))
    indices = [np.flatnonzero(mask)[0] for mask in candidates]
    values = shap.TreeExplainer(model)(valid.iloc[indices]).values
    cases = []
    for i, pos in enumerate(indices):
        cls = pred[pos]
        contributions = values[i, :, cls]
        top = np.argsort(-np.abs(contributions))[:4]
        cases.append(dict(
            fields=frame.iloc[test[pos]][INPUTS].to_dict(),
            prediction=CLASSES[cls], expected=CLASSES[expected[pos]],
            scores={name: round(float(p)*100, 1) for name, p in zip(CLASSES, probabilities[pos])},
            factors=[(valid.columns[j], round(float(contributions[j]), 3)) for j in top],
        ))
    folder = Path(__file__).resolve().parents[2] / "docs/demo"
    template = (folder / "template.html").read_text(encoding="utf8")
    data = json.dumps(cases, ensure_ascii=False).replace("<", r"\u003c")
    (folder / "index.html").write_text(template.replace("__CASES__", data), encoding="utf8")


if __name__ == "__main__":
    main()
