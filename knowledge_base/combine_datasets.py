import os
import pandas as pd

DATASET_DIR = "datasets"

STANDARD_COLUMNS = [
    "bug_id",
    "title",
    "description",
    "root_cause",
    "resolution",
    "status",
    "product",
    "component",
    "severity",
    "priority",
    "source",
    "source_url"
]


def load_dataset(filename):
    path = os.path.join(DATASET_DIR, filename)

    if os.path.exists(path):
        return pd.read_csv(path, low_memory=False)

    print(f"File not found: {path}")
    return pd.DataFrame()


def standardize_mozilla(df):
    return df.reindex(columns=STANDARD_COLUMNS)


def standardize_apache(df):
    return df.reindex(columns=STANDARD_COLUMNS)


def standardize_eclipse(df):
    result = pd.DataFrame()

    result["bug_id"] = "ECLIPSE-" + df["ID"].astype(str)
    result["title"] = df["Summary"]
    result["description"] = df["Description"]
    result["root_cause"] = ""
    result["resolution"] = df["Resolution"]
    result["status"] = df["Status"]
    result["product"] = df["Product"]
    result["component"] = df["Component"]
    result["severity"] = df["Severity"]
    result["priority"] = df["Priority"]
    result["source"] = "Eclipse Bugzilla"
    result["source_url"] = df["Issue URL"]

    return result.reindex(columns=STANDARD_COLUMNS)


def main():
    print("Combining historical bug datasets...")

    historical = load_dataset("historical_bugs.csv")
    mozilla = standardize_mozilla(
        load_dataset("mozilla_bugs.csv")
    )
    apache = standardize_apache(
        load_dataset("apache_bugs.csv")
    )
    eclipse = standardize_eclipse(
        load_dataset("eclipse_bugs.csv")
    )

    # Add source information to the original sample records
    historical["source"] = "Local Sample"
    historical["source_url"] = ""

    for column in STANDARD_COLUMNS:
        if column not in historical.columns:
            historical[column] = ""

    # Combine all datasets
    combined = pd.concat(
        [historical, mozilla, apache, eclipse],
        ignore_index=True
    )

    # Clean missing values
    combined = combined.fillna("")

    # Remove records without titles
    combined = combined[
        combined["title"].astype(str).str.strip() != ""
    ]

    # Remove duplicate bug IDs
    combined = combined.drop_duplicates(
        subset=["bug_id"],
        keep="first"
    )

    combined = combined[STANDARD_COLUMNS]

    # Save standardized dataset
    output_path = os.path.join(
        DATASET_DIR,
        "combined_historical_bugs.csv"
    )

    combined.to_csv(output_path, index=False)

    print("\nDataset combination completed!")
    print("Total records:", len(combined))
    print("\nRecords by source:")
    print(combined["source"].value_counts())
    print("\nSaved to:", output_path)


if __name__ == "__main__":
    main()
