"""A skipped regime class must not be used as a probability index."""

import sys
import types


class _Unused:
    pass


def _stub(name, **attrs):
    module = types.ModuleType(name)
    for key, value in attrs.items():
        setattr(module, key, value)
    sys.modules[name] = module


try:
    import sklearn.ensemble  # noqa: F401
except ImportError:
    _stub("sklearn")
    _stub("sklearn.ensemble", RandomForestClassifier=_Unused)
    _stub("sklearn.model_selection", train_test_split=_Unused, cross_val_score=_Unused)
    _stub("sklearn.preprocessing", StandardScaler=_Unused)
    _stub("sklearn.metrics", classification_report=_Unused, accuracy_score=_Unused)

from quantshift_core.ml_regime_classifier import probability_for_label


def test_label_uses_its_column_when_a_class_is_missing():
    # Classes 0, 1, and 3. Label 3 is the third column, not index 3.
    confidence = probability_for_label([0.1, 0.2, 0.7], [0, 1, 3], 3)
    assert confidence == 0.7


def test_unknown_label_does_not_guess_a_column():
    assert probability_for_label([0.5, 0.5, 0.0], [0, 1, 2], 3) is None
