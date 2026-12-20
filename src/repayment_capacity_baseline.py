from sklearn.compose import ColumnTransformer, make_column_selector
from sklearn.dummy import DummyClassifier
from sklearn.impute import SimpleImputer
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.tree import DecisionTreeClassifier

from src.ml_data_split import load_and_split
from src.ml_feature_config import REPAYMENT_CAPACITY_FEATURES


def build_model():
    preprocessing = ColumnTransformer([
        (
            "numeric",
            SimpleImputer(strategy="median"),
            make_column_selector(dtype_include="number"),
        ),
        (
            "categorical",
            Pipeline([
                ("imputer", SimpleImputer(strategy="most_frequent")),
                ("encoder", OneHotEncoder(handle_unknown="ignore")),
            ]),
            make_column_selector(dtype_exclude="number"),
        ),
    ])

    return Pipeline([
        ("preprocessing", preprocessing),
        ("classifier", DecisionTreeClassifier(
            max_depth=5,
            min_samples_leaf=20,
            random_state=42,
        )),
    ])


def main():
    train, _ = load_and_split()
    X = train[REPAYMENT_CAPACITY_FEATURES]
    y = train["Repayment_Capacity"]

    folds = StratifiedKFold(
        n_splits=5, shuffle=True, random_state=42
    )

    for name, model in [
        ("Majority-class", DummyClassifier(strategy="most_frequent")),
        ("Decision tree", build_model()),
    ]:
        scores = cross_val_score(
            model, X, y,
            cv=folds, scoring="f1_macro", error_score="raise"
        )
        print(f"{name} mean macro F1: {scores.mean():.3f}")
        print(f"Fold scores: {scores.round(3)}")

    print("PASS: Cross-validation complete. Test set not evaluated.")


if __name__ == "__main__":
    main()