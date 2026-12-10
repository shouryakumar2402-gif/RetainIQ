import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)


def evaluate_model(model, X_test, y_test):
    if len(X_test) != len(y_test):
        raise ValueError("X_test and y_test must contain the same number of rows")
    if len(y_test) == 0:
        raise ValueError("Cannot evaluate a model with an empty test set")

    actual = pd.Series(y_test)
    predicted = model.predict(X_test)
    results = {
        "Accuracy": float(accuracy_score(actual, predicted)),
        "Precision": float(
            precision_score(actual, predicted, zero_division=0)
        ),
        "Recall": float(recall_score(actual, predicted, zero_division=0)),
        "F1_Score": float(f1_score(actual, predicted, zero_division=0)),
    }

    classes = getattr(model, "classes_", None)
    if classes is None and hasattr(model, "named_steps"):
        classifier = model.named_steps.get("randomforestclassifier")
        classes = getattr(classifier, "classes_", None)

    if (
        len(pd.unique(actual)) == 2
        and hasattr(model, "predict_proba")
        and classes is not None
        and 1 in classes
    ):
        positive_index = list(classes).index(1)
        probabilities = model.predict_proba(X_test)[:, positive_index]
        if np.isfinite(probabilities).all():
            results["ROC_AUC"] = float(
                roc_auc_score(actual, probabilities)
            )

    return results
