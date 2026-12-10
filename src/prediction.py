import pandas as pd


def predict_churn(model, X):
    if not isinstance(X, pd.DataFrame):
        raise TypeError("X must be a pandas DataFrame")
    if X.empty:
        raise ValueError("X must contain at least one customer")

    predictions = model.predict(X)
    results = pd.DataFrame(
        {"Churn_Prediction": predictions},
        index=X.index,
    )

    if hasattr(model, "predict_proba"):
        classes = getattr(model, "classes_", None)
        if classes is None and hasattr(model, "named_steps"):
            classifier = model.named_steps.get("randomforestclassifier")
            classes = getattr(classifier, "classes_", None)
        if classes is not None and 1 in classes:
            positive_index = list(classes).index(1)
            probabilities = model.predict_proba(X)[:, positive_index]
            results["Churn_Probability"] = probabilities

    return results
