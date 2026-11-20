
import pandas as pd
import pytest

from pathlib import Path
from agents.triage_agent import TriageAgent


DATASET_PATH = Path("datasets/combined_historical_bugs.csv")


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


def evaluate_dataset():

    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATASET_PATH}"
        )

    df = pd.read_csv(DATASET_PATH)

    triage_agent = TriageAgent()

    severity_correct = 0
    severity_total = 0

    priority_correct = 0
    priority_total = 0

    for _, row in df.iterrows():

        title = str(row.get("title", "") or "")
        description = str(row.get("description", "") or "")
        root_cause = str(row.get("root_cause", "") or "")

        bug_text = " ".join([
            title,
            description,
            root_cause
        ])

        if not bug_text.strip() or bug_text.strip().lower() == "nan":
            continue

        prediction = triage_agent.analyze(
            error_message=bug_text
        )

        expected_severity = normalize_label(
            row.get("severity"),
            SEVERITY_MAPPING
        )

        if expected_severity is not None:

            severity_total += 1

            if prediction["severity"] == expected_severity:
                severity_correct += 1

        expected_priority = normalize_label(
            row.get("priority"),
            PRIORITY_MAPPING
        )

        if expected_priority is not None:

            priority_total += 1

            if prediction["priority"] == expected_priority:
                priority_correct += 1

    severity_accuracy = (
        severity_correct / severity_total * 100
        if severity_total else 0
    )

    priority_accuracy = (
        priority_correct / priority_total * 100
        if priority_total else 0
    )

    return {
        "dataset_records": len(df),
        "severity_correct": severity_correct,
        "severity_total": severity_total,
        "severity_accuracy": severity_accuracy,
        "priority_correct": priority_correct,
        "priority_total": priority_total,
        "priority_accuracy": priority_accuracy
    }


def test_historical_dataset_accuracy():

    results = evaluate_dataset()

    assert results["dataset_records"] > 0
    assert results["severity_total"] > 0
    assert results["priority_total"] > 0

    assert 0 <= results["severity_accuracy"] <= 100
    assert 0 <= results["priority_accuracy"] <= 100


def main():

    results = evaluate_dataset()

    print("\n===== HISTORICAL DATASET VALIDATION =====")

    print("\n===== RESULTS =====")

    print(
        f"Severity Accuracy: {results['severity_accuracy']:.2f}% "
        f"({results['severity_correct']}/{results['severity_total']})"
    )

    print(
        f"Priority Accuracy: {results['priority_accuracy']:.2f}% "
        f"({results['priority_correct']}/{results['priority_total']})"
    )

    print("\nValidation completed.")


if __name__ == "__main__":
    main()
