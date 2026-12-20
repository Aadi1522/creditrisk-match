from pathlib import Path

import pandas as pd

folder = Path("data/processed")

details = pd.read_excel(folder / "Final_Lender_Matching_Results.xlsx")
summary = pd.read_excel(folder / "Applicant_Level_Matching_Summary.xlsx")

keys = ["Applicant_ID", "Lender_Name", "Product_Name"]
status = "Overall_Lender_Matching"

print("Rows with missing keys:", details[keys].isna().any(axis=1).sum())
print("Duplicate key rows:", details.duplicated(keys).sum())
print("Duplicate summary IDs:", summary["Applicant_ID"].duplicated().sum())

print("\nMatching statuses:")
print(details[status].value_counts(dropna=False).to_string())

detail_ids = set(details["Applicant_ID"].dropna())
summary_ids = set(summary["Applicant_ID"].dropna())

print("\nIDs only in details:", len(detail_ids - summary_ids))
print("IDs only in summary:", len(summary_ids - detail_ids))

count_columns = [
    "Potential_Lender_Count",
    "Not_Match_Count",
    "Excluded_Count",
]
summary_totals = summary[count_columns].sum(axis=1)
detail_totals = details.groupby("Applicant_ID").size()

expected_totals = summary["Applicant_ID"].map(detail_totals)
print("Applicants with total count mismatch:",
      (summary_totals != expected_totals).sum())


status_to_column = {
    "Potential Match - Verification Required": "Potential_Lender_Count",
    "Not a Match - Criteria Not Met": "Not_Match_Count",
    "Excluded - Product Not Applicable": "Excluded_Count",
    "Excluded - Product Not Verified": "Excluded_Count",
}

unmapped = details.loc[
    ~details[status].isin(status_to_column), status
]

print("\nUnmapped status rows:", len(unmapped))

if unmapped.empty:
    counts = (
        details.assign(category=details[status].map(status_to_column))
        .groupby(["Applicant_ID", "category"])
        .size()
        .unstack(fill_value=0)
        .reindex(columns=count_columns, fill_value=0)
    )

    expected = counts.reindex(summary["Applicant_ID"], fill_value=0)
    actual = summary.set_index("Applicant_ID")[count_columns]

    mismatches = actual.ne(expected).any(axis=1)
    print("Applicants with category count mismatch:", mismatches.sum())


from src.matching_engine import assess_applicant

applicant_id = "APP0755"

applicants = pd.read_excel(
    folder / "applicant_preprocessed_dataset.xlsx"
)
applicant = applicants.loc[
    applicants["Applicant_ID"] == applicant_id
].iloc[0]

updated = assess_applicant(applicant.to_dict())
original = details.loc[
    details["Applicant_ID"] == applicant_id
]

fields = details.columns[52:59].tolist()

comparison = original[keys + fields].merge(
    updated[keys + fields],
    on=keys,
    how="outer",
    suffixes=("_old", "_new"),
    indicator=True,
    validate="one_to_one",
)

print("\nRow alignment:")
print(comparison["_merge"].value_counts().to_string())

print("\nChanged assessment fields:")
for field in fields:
    old = comparison[f"{field}_old"].fillna("")
    new = comparison[f"{field}_new"].fillna("")
    changed = comparison.loc[
        old != new, keys + [f"{field}_old", f"{field}_new"]
    ]
    if not changed.empty:
        print(changed.to_string(index=False))

print("\nFull dataset comparison:")

updated_all = pd.concat(
    [assess_applicant(row.to_dict()) for _, row in applicants.iterrows()],
    ignore_index=True,
)

comparison_all = details[keys + fields].merge(
    updated_all[keys + fields],
    on=keys,
    how="outer",
    suffixes=("_old", "_new"),
    indicator=True,
    validate="one_to_one",
)

print(comparison_all["_merge"].value_counts().to_string())

aligned = comparison_all.loc[comparison_all["_merge"] == "both"]

changed_any = pd.Series(False, index=aligned.index)

for field in fields:
    old = aligned[f"{field}_old"].fillna("")
    new = aligned[f"{field}_new"].fillna("")
    changed = old != new
    changed_any |= changed
    print(f"{field}: {changed.sum()} changed rows")

print("Applicants with any change:",
      aligned.loc[changed_any, "Applicant_ID"].nunique())



experience = "Experience_Assessment"
overall = "Overall_Lender_Matching"

experience_changed = (
    aligned[f"{experience}_old"].fillna("")
    != aligned[f"{experience}_new"].fillna("")
)

changes = aligned.loc[experience_changed].copy()

expected_change = (
    changes["Lender_Name"].eq("Aditya Birla Finance")
    & changes["Product_Name"].eq("Professional Loan for CA")
    & changes[f"{experience}_old"].eq("Below Minimum")
    & changes[f"{experience}_new"].eq("Needs Confirmation")
)

print("\nExperience changes:", len(changes))
print("Expected changes:", expected_change.sum())
print("Unexpected changes:", (~expected_change).sum())

overall_changed = (
    aligned[f"{overall}_old"].fillna("")
    != aligned[f"{overall}_new"].fillna("")
)

print("Overall changes without experience change:",
      (overall_changed & ~experience_changed).sum())

print("\nOverall status transitions:")
print(
    aligned.loc[overall_changed]
    .groupby([f"{overall}_old", f"{overall}_new"])
    .size()
    .to_string()
)



print("\nPreparing updated workbooks:")

updated_details = details.copy()

# Align the updated assessments with the original row order.
new_values = updated_all.set_index(keys).reindex(
    pd.MultiIndex.from_frame(details[keys])
)

for field in [experience, overall]:
    updated_details[field] = new_values[field].to_numpy()

# Recalculate the summary using the updated statuses.
new_counts = (
    updated_details.assign(
        category=updated_details[status].map(status_to_column)
    )
    .groupby(["Applicant_ID", "category"])
    .size()
    .unstack(fill_value=0)
    .reindex(columns=count_columns, fill_value=0)
)

updated_summary = summary.copy()

for column in count_columns:
    updated_summary[column] = updated_summary["Applicant_ID"].map(
        new_counts[column]
    )

print("Detailed rows:", len(updated_details))
print("Summary rows:", len(updated_summary))
print("Missing summary counts:", updated_summary[count_columns].isna().sum().sum())
print("Updated summary totals:")
print(updated_summary[count_columns].sum().to_string())



details_path = folder / "Final_Lender_Matching_Results_Updated.xlsx"
summary_path = folder / "Applicant_Level_Matching_Summary_Updated.xlsx"

if not details_path.exists() or not summary_path.exists():
    raise FileNotFoundError("An updated workbook is missing.")

updated_details.to_excel(details_path, index=False)
updated_summary.to_excel(summary_path, index=False)

print("\nSaved updated workbooks:")
print(details_path)
print(summary_path)



saved_details = pd.read_excel(details_path)
saved_summary = pd.read_excel(summary_path)

print("\nSaved workbook verification:")
print("Detailed rows:", len(saved_details))
print("Summary rows:", len(saved_summary))

for name, saved, expected in [
    ("Details", saved_details, updated_details),
    ("Summary", saved_summary, updated_summary),
]:
    try:
        pd.testing.assert_frame_equal(
            saved, expected, check_dtype=False, check_exact=True
        )
        print(f"{name}: PASS")
    except AssertionError as error:
        print(f"{name}: FAIL")
        print(error)