
import pandas as pd

from agents.triage_agent import TriageAgent


DATASET_PATH = "datasets/combined_historical_bugs.csv"

triage_agent = TriageAgent()


# Normalize historical severity labels
SEVERITY_MAPPING = {
    "critical": "Critical",
    "blocker": "Critical",
    "major": "High",
    "s2": "High",
    "s3": "Medium",
    "normal": "Medium",
    "minor": "Low",
    "s4": "Low",
    "enhancement": "Low"
}


# Normalize historical priority labels
PRIORITY_MAPPING = {
    "blocker": "P1",
    "major": "P2",
    "p2": "P2",
    "p3": "P3",
    "minor": "P4",
    "p4": "P4",
    "p5": "P5"
}


def normalize_label(value, mapping):
    if pd.isna(value):
        return None

    value = str(value).strip().lower()

    if value in ["", "--", "nan", "none"]:
        return None

    return mapping.get(value)


def main():

    df = pd.read_csv(DATASET_PATH)

    severity_correct = 0
    severity_total = 0

    priority_correct = 0
    priority_total = 0

    print("\n===== HISTORICAL DATASET VALIDATION =====")

    for _, row in df.iterrows():

        title = str(row.get("title", "") or "")
        description = str(row.get("description", "") or "")
        root_cause = str(row.get("root_cause", "") or "")

        bug_text = " ".join([
            title,
            description,
            root_cause
        ])

        # Skip records without useful input
        if not bug_text.strip() or bug_text.strip().lower() == "nan":
            continue

        prediction = triage_agent.analyze(
            error_message=bug_text
        )

        # Severity validation
        expected_severity = normalize_label(
            row.get("severity"),
            SEVERITY_MAPPING
        )

        if expected_severity is not None:
            severity_total += 1

            if prediction["severity"] == expected_severity:
                severity_correct += 1

        # Priority validation
        expected_priority = normalize_label(
            row.get("priority"),
            PRIORITY_MAPPING
        )

        if expected_priority is not None:
            priority_total += 1

            if prediction["priority"] == expected_priority:
                priority_correct += 1

    print("\n===== RESULTS =====")

    if severity_total:
        severity_accuracy = severity_correct / severity_total * 100

        print(
            f"Severity Accuracy: {severity_accuracy:.2f}% "
            f"({severity_correct}/{severity_total})"
        )
    else:
        print("No valid severity labels found.")

    if priority_total:
        priority_accuracy = priority_correct / priority_total * 100

        print(
            f"Priority Accuracy: {priority_accuracy:.2f}% "
            f"({priority_correct}/{priority_total})"
        )
    else:
        print("No valid priority labels found.")

    print("\nValidation completed.")


if __name__ == "__main__":
    main()
