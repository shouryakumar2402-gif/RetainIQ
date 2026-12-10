import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline


def train_model(X_train, y_train):
    if not isinstance(X_train, pd.DataFrame):
        raise TypeError("X_train must be a pandas DataFrame")
    if X_train.empty or X_train.shape[1] == 0:
        raise ValueError("X_train must contain at least one feature")

    target = pd.Series(y_train, index=X_train.index)
    if target.isna().any():
        raise ValueError("y_train must not contain missing target values")
    if target.nunique() < 2:
        raise ValueError("y_train must contain at least two target classes")

    model = make_pipeline(
        SimpleImputer(strategy="median"),
        RandomForestClassifier(
            n_estimators=200,
            class_weight="balanced",
            random_state=42,
            n_jobs=-1,
        ),
    )
    model.fit(X_train, target)
    return model
