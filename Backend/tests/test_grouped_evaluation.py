import numpy as np
import pandas as pd
import pytest

from scripts.grouped_evaluation import INPUTS, encode, evaluation_sets


def test_grouped_holdout_and_cv():
    # Two requests per input, with different IDs and sometimes different labels.
    frame = pd.DataFrame({col: ["default"] * 120 for col in INPUTS})
    frame["ticket_id"] = range(120)
    frame["team"] = [f"team-{i // 2}" for i in range(120)]
    labels = np.arange(120) % 3
    outer, folds = evaluation_sets(frame, labels)
    train, test = outer[:2]
    assert len(folds) == 5
    assert set(train.index).isdisjoint(test.index)
    assert sorted(list(train.index) + list(test.index)) == list(range(120))
    assert sorted(i for _, valid, _, _ in folds for i in valid.index) == sorted(train.index)
    for left, right, _, _ in [outer, *folds]:
        assert set(left.index).isdisjoint(right.index)
        assert set(frame.loc[left.index, "team"]).isdisjoint(frame.loc[right.index, "team"])
        assert (right["team_encoded"] == -1).all()
        assert (left["team_encoded"] >= 0).all()
    for left, right, _, _ in folds:
        assert set(left.index) | set(right.index) == set(train.index)


def test_duplicate_model_inputs_are_rejected():
    frame = pd.DataFrame({col: ["same", "same"] for col in INPUTS})
    with pytest.raises(ValueError, match="Identical model inputs"):
        encode(frame, np.array([0, 1]), [0], [1])
