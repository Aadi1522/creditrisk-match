from sklearn.metrics import classification_report, confusion_matrix, f1_score

from src.ml_data_split import load_and_split
from src.ml_feature_config import REPAYMENT_CAPACITY_FEATURES
from src.repayment_capacity_baseline import build_model


def main():
    train, test = load_and_split()
    target = "Repayment_Capacity"

    X_train = train[REPAYMENT_CAPACITY_FEATURES]
    y_train = train[target]
    X_test = test[REPAYMENT_CAPACITY_FEATURES]
    y_test = test[target]

    model = build_model()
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