"""Compatibility loader for scikit-learn estimators under strict Windows Application Control.

If importing `sklearn.ensemble` or `sklearn.cluster` triggers a DLL block on
optional submodules (_hist_gradient_boosting or _agglomerative), this module
loads the required estimators directly from `_forest` and `_kmeans` and exposes
them on `sklearn.ensemble` / `sklearn.cluster` so MLflow flavor inspection works.
"""
import pathlib
import sys
import types
import sklearn


def _ensure_ensemble_stub() -> None:
    if "sklearn.ensemble" in sys.modules:
        return
    pkg_root = pathlib.Path(sklearn.__file__).parent / "ensemble"
    pkg = types.ModuleType("sklearn.ensemble")
    pkg.__path__ = [str(pkg_root)]
    sys.modules["sklearn.ensemble"] = pkg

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
    from sklearn.tree import DecisionTreeClassifier

    try:
        from sklearn.ensemble import RandomForestClassifier
    except ImportError:
        _ensure_ensemble_stub()
        from sklearn.ensemble._forest import RandomForestClassifier

    return LogisticRegression, RandomForestClassifier, DecisionTreeClassifier


def get_regression_estimators():
    from sklearn.linear_model import LinearRegression

    try:
        from sklearn.ensemble import RandomForestRegressor
    except ImportError:
        _ensure_ensemble_stub()
        from sklearn.ensemble._forest import RandomForestRegressor

    return LinearRegression, RandomForestRegressor


def get_clustering_estimator():
    try:
        from sklearn.cluster import KMeans
    except ImportError:
        _ensure_cluster_stub()
        from sklearn.cluster._kmeans import KMeans

    return KMeans
