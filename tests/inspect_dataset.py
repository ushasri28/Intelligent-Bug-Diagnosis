
import pandas as pd

DATASET_PATH = "datasets/combined_historical_bugs.csv"

df = pd.read_csv(DATASET_PATH)

# Remove missing and placeholder values
invalid_values = ["", "--", "nan", "none"]

for column in ["severity", "priority", "component"]:
    df[column] = df[column].fillna("").astype(str).str.strip()

    df[column] = df[column].apply(
        lambda value: ""
        if value.lower() in invalid_values
        else value
    )

print("\n===== DATASET VALIDATION SUMMARY =====")

print("Total records:", len(df))

for column in ["severity", "priority", "component"]:
    valid_count = (df[column] != "").sum()

    print(
        f"{column.title()} labelled records:",
        valid_count
    )

print("\n===== AVAILABLE SEVERITY LABELS =====")
print(df["severity"].value_counts())

print("\n===== AVAILABLE PRIORITY LABELS =====")
print(df["priority"].value_counts())

print("\n===== AVAILABLE COMPONENT LABELS =====")
print(df["component"].value_counts().head(20))

print("\n===== SAMPLE LABELLED RECORDS =====")

print(
    df[
        (df["severity"] != "") &
        (df["component"] != "")
    ][
        ["bug_id", "title", "description", "severity",
         "priority", "component"]
    ].head(10).to_string(index=False)
)
