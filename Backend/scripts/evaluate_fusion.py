"""Sanity check of the fusion MLP on a second simulation, not real tickets.

Run in Backend with python -m scripts.evaluate_fusion. Does not load or
replace deployed weights. Labels drive the simulator, so even a perfect
score here is not evidence of generalization to bank requests.
"""
import json
from pathlib import Path

from sklearn.metrics import accuracy_score, confusion_matrix, f1_score

from app.services.nn_fusion_engine import INT_TO_LEVEL, NNFusionEngine


def main():
    engine = NNFusionEngine()
    engine._pretrain(persist=False)
    features, labels = engine._generate_synthetic_data(n=3000, seed=43)
    predicted = engine._model.predict(engine._scaler.transform(features))
    result = {
        "scope": "MLP only, label-conditioned simulation, not end-to-end",
        "train_seed": 42,
        "test_seed": 43,
        "test_size": len(labels),
        "accuracy": round(accuracy_score(labels, predicted), 4),
        "macro_f1": round(f1_score(labels, predicted, average="macro"), 4),
        "classes": [INT_TO_LEVEL[i] for i in range(3)],
        "rows_true_cols_pred": confusion_matrix(labels, predicted, labels=[0, 1, 2]).tolist(),
    }
    dest = Path(__file__).resolve().parents[2] / "docs/results/fusion_simulation.json"
    dest.parent.mkdir(exist_ok=True, parents=True)
    dest.write_text(json.dumps(result, indent=2) + "\n", encoding="utf8")
    print(result)


if __name__ == "__main__":
    main()
