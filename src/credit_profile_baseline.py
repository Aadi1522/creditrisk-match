import argparse

from sklearn.compose import ColumnTransformer, make_column_selector
from sklearn.impute import SimpleImputer
from sklearn.metrics import classification_report, confusion_matrix, f1_score
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.tree import DecisionTreeClassifier

from src.ml_data_split import load_and_split
from src.ml_feature_config import CREDIT_PROFILE_FEATURES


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
    parser = argparse.ArgumentParser()
    parser.add_argument("--evaluate", action="store_true")
    args = parser.parse_args()

    train, test = load_and_split()
    X_train = train[CREDIT_PROFILE_FEATURES]
    y_train = train["Credit_Profile_Category"]
    model = build_model()

    if not args.evaluate:
        folds = StratifiedKFold(
            n_splits=5, shuffle=True, random_state=42
        )
        scores = cross_val_score(
            model, X_train, y_train,
            cv=folds, scoring="f1_macro", error_score="raise"
        )
        print(f"Mean cross-validation macro F1: {scores.mean():.3f}")
        print(f"Fold scores: {scores.round(3)}")
        print("Test set not evaluated.")
        return

    X_test = test[CREDIT_PROFILE_FEATURES]
    y_test = test["Credit_Profile_Category"]

    model.fit(X_train, y_train)
    predictions = model.predict(X_test)
    labels = sorted(y_train.unique())

    print(f"Training applicants: {len(train)}")
    print(f"Test applicants: {len(test)}")
    print(f"Test macro F1: {f1_score(y_test, predictions, average='macro'):.3f}")
    print("\nClassification report:")
    print(classification_report(
        y_test, predictions, labels=labels, zero_division=0
    ))
    print("Confusion matrix: rows = actual, columns = predicted")
    print(f"Class order: {labels}")
    print(confusion_matrix(y_test, predictions, labels=labels))
    print("HOLDOUT EVALUATION COMPLETE")


if __name__ == "__main__":
    main()