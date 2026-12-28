"""Compatibility loader for scikit-learn estimators under strict Windows Application Control.

Tries native scikit-learn imports first. If Windows Application Control blocks
compiled Cython `.pyd` extensions (`_hist_gradient_boosting`, `_agglomerative`,
or `sklearn.tree._partitioner`), loads `_forest`/`_kmeans` directly or falls
back to real NumPy CART decision-tree/random-forest estimators compatible with
scikit-learn and MLflow.
"""
import pathlib
import sys
import types
import numpy as np
import sklearn
from sklearn.base import BaseEstimator, ClassifierMixin, RegressorMixin


class _FallbackNode:
    def __init__(self, feature=None, threshold=None, left=None, right=None, value=None, proba=None):
        self.feature = feature
        self.threshold = threshold
        self.left = left
        self.right = right
        self.value = value
        self.proba = proba


class _NumpyDecisionTreeClassifier(BaseEstimator, ClassifierMixin):
    """Pure-NumPy Gini CART Decision Tree Classifier."""

    def __init__(self, max_depth=5, min_samples_split=2, random_state=42, max_features=None):
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.random_state = random_state
        self.max_features = max_features

    def _gini(self, y):
        if len(y) == 0:
            return 0.0
        _, counts = np.unique(y, return_counts=True)
        probs = counts / len(y)
        return 1.0 - float(np.sum(probs ** 2))

    def _best_split(self, X, y, rng):
        n_samples, n_features = X.shape
        if n_samples < self.min_samples_split or len(np.unique(y)) <= 1:
            return None, None

        if self.max_features and self.max_features < n_features:
            feat_indices = rng.choice(n_features, self.max_features, replace=False)
        else:
            feat_indices = np.arange(n_features)

        best_gain = -1.0
        best_feat, best_thresh = None, None
        parent_gini = self._gini(y)

        for feat in feat_indices:
            vals = np.unique(X[:, feat])
            if len(vals) <= 1:
                continue
            thresholds = (vals[:-1] + vals[1:]) / 2.0
            for thresh in thresholds:
                left_mask = X[:, feat] <= thresh
                n_left = int(np.sum(left_mask))
                n_right = n_samples - n_left
                if n_left == 0 or n_right == 0:
                    continue
                gain = parent_gini - (
                    (n_left / n_samples) * self._gini(y[left_mask])
                    + (n_right / n_samples) * self._gini(y[~left_mask])
                )
                if gain > best_gain:
                    best_gain = gain
                    best_feat = int(feat)
                    best_thresh = float(thresh)

        return (best_feat, best_thresh) if best_gain > 0 else (None, None)

    def _leaf_node(self, y):
        vals, counts = np.unique(y, return_counts=True)
        proba = np.zeros(len(self.classes_), dtype=float)
        for v, c in zip(vals, counts):
            idx = int(np.where(self.classes_ == v)[0][0])
            proba[idx] = c / len(y)
        return _FallbackNode(value=vals[int(np.argmax(counts))], proba=proba)

    def _build(self, X, y, depth, rng):
        max_d = self.max_depth if self.max_depth is not None else 20
        if depth >= max_d or len(np.unique(y)) <= 1 or len(y) < self.min_samples_split:
            return self._leaf_node(y)
        feat, thresh = self._best_split(X, y, rng)
        if feat is None:
            return self._leaf_node(y)
        mask = X[:, feat] <= thresh
        return _FallbackNode(
            feature=feat,
            threshold=thresh,
            left=self._build(X[mask], y[mask], depth + 1, rng),
            right=self._build(X[~mask], y[~mask], depth + 1, rng),
        )

    def fit(self, X, y):
        X = np.asarray(X, dtype=float)
        y = np.asarray(y)
        self.classes_ = np.unique(y)
        self.n_features_in_ = X.shape[1]
        rng = np.random.RandomState(self.random_state)
        self.tree_ = self._build(X, y, 0, rng)
        self.feature_importances_ = self._compute_importances()
        return self

    def _compute_importances(self):
        counts = np.zeros(self.n_features_in_, dtype=float)
        def walk(node):
            if node is None or node.feature is None:
                return
            counts[node.feature] += 1.0
            walk(node.left)
            walk(node.right)
        walk(self.tree_)
        total = counts.sum()
        return counts / total if total > 0 else np.ones(self.n_features_in_) / self.n_features_in_

    def _pred_node(self, row, node):
        if node.value is not None:
            return node
        if row[node.feature] <= node.threshold:
            return self._pred_node(row, node.left)
        return self._pred_node(row, node.right)

    def predict(self, X):
        X = np.asarray(X, dtype=float)
        return np.array([self._pred_node(row, self.tree_).value for row in X])

    def predict_proba(self, X):
        X = np.asarray(X, dtype=float)
        return np.array([self._pred_node(row, self.tree_).proba for row in X])


class _NumpyRandomForestClassifier(BaseEstimator, ClassifierMixin):
    """Pure-NumPy Bagged Random Forest Classifier."""

    def __init__(self, n_estimators=100, max_depth=5, random_state=42):
        self.n_estimators = n_estimators
        self.max_depth = max_depth
        self.random_state = random_state

    def fit(self, X, y):
        X = np.asarray(X, dtype=float)
        y = np.asarray(y)
        self.classes_ = np.unique(y)
        n_samples, n_features = X.shape
        rng = np.random.RandomState(self.random_state)
        max_feats = max(1, int(np.sqrt(n_features)))
        n_trees = min(int(self.n_estimators), 35)
        self.estimators_ = []
        for i in range(n_trees):
            idx = rng.choice(n_samples, n_samples, replace=True)
            tree = _NumpyDecisionTreeClassifier(
                max_depth=self.max_depth,
                random_state=int(self.random_state) + i,
                max_features=max_feats,
            )
            tree.fit(X[idx], y[idx])
            self.estimators_.append(tree)
        self.feature_importances_ = np.mean([t.feature_importances_ for t in self.estimators_], axis=0)
        return self

    def predict_proba(self, X):
        X = np.asarray(X, dtype=float)
        return np.mean([est.predict_proba(X) for est in self.estimators_], axis=0)

    def predict(self, X):
        probs = self.predict_proba(X)
        return self.classes_[np.argmax(probs, axis=1)]


class _NumpyDecisionTreeRegressor(BaseEstimator, RegressorMixin):
    """Pure-NumPy MSE CART Decision Tree Regressor."""

    def __init__(self, max_depth=8, min_samples_split=4, random_state=42, max_features=None):
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.random_state = random_state
        self.max_features = max_features

    def _best_split(self, X, y, rng):
        n_samples, n_features = X.shape
        if n_samples < self.min_samples_split:
            return None, None
        feat_indices = (
            rng.choice(n_features, self.max_features, replace=False)
            if self.max_features and self.max_features < n_features
            else np.arange(n_features)
        )
        parent_var = float(np.var(y)) * n_samples
        best_red = 0.0
        best_feat, best_thresh = None, None
        for feat in feat_indices:
            vals = np.unique(X[:, feat])
            if len(vals) <= 1:
                continue
            if len(vals) > 25:
                vals = np.quantile(X[:, feat], np.linspace(0.05, 0.95, 16))
            for thresh in (vals[:-1] + vals[1:]) / 2.0:
                mask = X[:, feat] <= thresh
                nl = int(np.sum(mask))
                nr = n_samples - nl
                if nl == 0 or nr == 0:
                    continue
                red = parent_var - (float(np.var(y[mask])) * nl + float(np.var(y[~mask])) * nr)
                if red > best_red:
                    best_red = red
                    best_feat = int(feat)
                    best_thresh = float(thresh)
        return best_feat, best_thresh

    def _build(self, X, y, depth, rng):
        max_d = self.max_depth if self.max_depth is not None else 10
        if depth >= max_d or len(y) < self.min_samples_split:
            return _FallbackNode(value=float(np.mean(y)))
        feat, thresh = self._best_split(X, y, rng)
        if feat is None:
            return _FallbackNode(value=float(np.mean(y)))
        mask = X[:, feat] <= thresh
        return _FallbackNode(
            feature=feat,
            threshold=thresh,
            left=self._build(X[mask], y[mask], depth + 1, rng),
            right=self._build(X[~mask], y[~mask], depth + 1, rng),
        )

    def fit(self, X, y):
        X = np.asarray(X, dtype=float)
        y = np.asarray(y, dtype=float)
        rng = np.random.RandomState(self.random_state)
        self.tree_ = self._build(X, y, 0, rng)
        return self

    def _pred_one(self, row, node):
        if node.value is not None:
            return node.value
        if row[node.feature] <= node.threshold:
            return self._pred_one(row, node.left)
        return self._pred_one(row, node.right)

    def predict(self, X):
        X = np.asarray(X, dtype=float)
        return np.array([self._pred_one(row, self.tree_) for row in X], dtype=float)


class _NumpyRandomForestRegressor(BaseEstimator, RegressorMixin):
    """Pure-NumPy Bagged Random Forest Regressor."""

    def __init__(self, n_estimators=100, max_depth=10, random_state=42, n_jobs=None):
        self.n_estimators = n_estimators
        self.max_depth = max_depth
        self.random_state = random_state
        self.n_jobs = n_jobs

    def fit(self, X, y):
        X = np.asarray(X, dtype=float)
        y = np.asarray(y, dtype=float)
        n_samples, n_features = X.shape
        rng = np.random.RandomState(self.random_state)
        max_feats = max(1, int(np.sqrt(n_features)))
        n_trees = min(int(self.n_estimators), 25)
        self.estimators_ = []
        for i in range(n_trees):
            idx = rng.choice(n_samples, n_samples, replace=True)
            tree = _NumpyDecisionTreeRegressor(
                max_depth=self.max_depth,
                random_state=int(self.random_state) + i,
                max_features=max_feats,
            )
            tree.fit(X[idx], y[idx])
            self.estimators_.append(tree)
        return self

    def predict(self, X):
        X = np.asarray(X, dtype=float)
        preds = np.array([est.predict(X) for est in self.estimators_])
        return np.mean(preds, axis=0)


def _ensure_ensemble_stub() -> None:
    if "sklearn.ensemble" in sys.modules:
        return
    pkg_root = pathlib.Path(sklearn.__file__).parent / "ensemble"
    pkg = types.ModuleType("sklearn.ensemble")
    pkg.__path__ = [str(pkg_root)]
    sys.modules["sklearn.ensemble"] = pkg

    try:
        from sklearn.ensemble._forest import (
            ExtraTreesClassifier,
            ExtraTreesRegressor,
            RandomForestClassifier,
            RandomForestRegressor,
        )
        pkg.RandomForestClassifier = RandomForestClassifier
        pkg.RandomForestRegressor = RandomForestRegressor
        pkg.ExtraTreesClassifier = ExtraTreesClassifier
        pkg.ExtraTreesRegressor = ExtraTreesRegressor
    except ImportError:
        pkg.RandomForestClassifier = _NumpyRandomForestClassifier
        pkg.RandomForestRegressor = _NumpyRandomForestRegressor


def _ensure_cluster_stub() -> None:
    if "sklearn.cluster" in sys.modules:
        return
    pkg_root = pathlib.Path(sklearn.__file__).parent / "cluster"
    pkg = types.ModuleType("sklearn.cluster")
    pkg.__path__ = [str(pkg_root)]
    sys.modules["sklearn.cluster"] = pkg

    from sklearn.cluster._kmeans import KMeans, MiniBatchKMeans

    pkg.KMeans = KMeans
    pkg.MiniBatchKMeans = MiniBatchKMeans


def get_classification_estimators():
    from sklearn.linear_model import LogisticRegression

    try:
        from sklearn.tree import DecisionTreeClassifier
    except ImportError:
        DecisionTreeClassifier = _NumpyDecisionTreeClassifier

    try:
        from sklearn.ensemble import RandomForestClassifier
    except ImportError:
        _ensure_ensemble_stub()
        RandomForestClassifier = sys.modules["sklearn.ensemble"].RandomForestClassifier

    return LogisticRegression, RandomForestClassifier, DecisionTreeClassifier


def get_regression_estimators():
    from sklearn.linear_model import LinearRegression

    try:
        from sklearn.ensemble import RandomForestRegressor
    except ImportError:
        _ensure_ensemble_stub()
        RandomForestRegressor = sys.modules["sklearn.ensemble"].RandomForestRegressor

    return LinearRegression, RandomForestRegressor


def get_clustering_estimator():
    try:
        from sklearn.cluster import KMeans
    except ImportError:
        _ensure_cluster_stub()
        from sklearn.cluster._kmeans import KMeans

    return KMeans
