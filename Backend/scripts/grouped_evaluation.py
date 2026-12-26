"""Grouped evaluation for synthetic requests. Never fit on the holdout."""
import numpy as np
from sklearn.base import clone
from sklearn.model_selection import StratifiedGroupKFold

from app.services.feature_extractor import FeatureExtractor

INPUTS = [
    "team", "role", "application", "environment", "access_type", "resource",
    "user_seniority", "request_reason", "manager_approval_status",
]


def partitions(frame, labels):
    """Keep identical inputs together even when IDs, timestamps or labels differ."""
    groups = frame.groupby(INPUTS, dropna=False, sort=False).ngroup()
    splitter = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)
    yield from splitter.split(frame, labels, groups)


def encode(frame, labels, train, test):
    left = frame.iloc[train][INPUTS].copy()
    right = frame.iloc[test][INPUTS].copy()
    extractor = FeatureExtractor().fit(left.copy())
    x_train, x_test = extractor.transform(left), extractor.transform(right)
    if set(map(tuple, x_train.to_numpy())).intersection(map(tuple, x_test.to_numpy())):
        raise ValueError("Identical model inputs found on both sides of the split")
    return x_train, x_test, labels[train], labels[test]


def evaluation_sets(frame, labels):
    """One fixed holdout and five internal folds shared by all candidates."""
    train, test = next(partitions(frame, labels))
    holdout = encode(frame, labels, train, test)
    inner = frame.iloc[train]
    folds = [encode(inner, labels[train], a, b)
             for a, b in partitions(inner, labels[train])]
    return holdout, folds


def cv_accuracy(model, folds):
    return np.array([clone(model).fit(x, y).score(valid, target)
                     for x, valid, y, target in folds])
