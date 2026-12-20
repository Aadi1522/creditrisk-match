from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

from src.ml_feature_config import TARGET_FEATURES


ROOT = Path(__file__).resolve().parent.parent
DATASET = ROOT / "data" / "processed" / "applicant_preprocessed_dataset.xlsx"


def load_and_split():
    df = pd.read_excel(DATASET, sheet_name="Processed_Applicants")

    if df["Applicant_ID"].isna().any() or df["Applicant_ID"].duplicated().any():
        raise ValueError("Applicant IDs must be present and unique.")

    for target in TARGET_FEATURES:
        if df[target].isna().any():
            raise ValueError(f"Missing labels in {target}.")

    train, test = train_test_split(
        df,
        test_size=0.20,
        random_state=42,
        stratify=df["Credit_Profile_Category"],
    )

    if set(train["Applicant_ID"]) & set(test["Applicant_ID"]):
        raise ValueError("Applicant IDs overlap between train and test.")

    return train, test


if __name__ == "__main__":
    train, test = load_and_split()

    print(f"Training applicants: {len(train)}")
    print(f"Test applicants: {len(test)}")
    print("PASS: No applicant IDs overlap.")

    for target in TARGET_FEATURES:
        print(f"\n{target}")
        print("Training counts:")
        print(train[target].value_counts().to_string())
        print("Test counts:")
        print(test[target].value_counts().to_string())