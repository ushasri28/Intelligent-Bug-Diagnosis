
import pandas as pd

from agents.triage_agent import TriageAgent


DATASET_PATH = "datasets/combined_historical_bugs.csv"

agent = TriageAgent()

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
    "p4": "P4"
}


def normalize(value, mapping):
    if pd.isna(value):
        return None

    value = str(value).strip().lower()

    if value in ["", "--", "nan", "none"]:
        return None

    return mapping.get(value)


def main():

    df = pd.read_csv(DATASET_PATH)

    severity_results = []
    priority_results = []

    for _, row in df.iterrows():

        fields = [
            row.get("title"),
            row.get("description"),
            row.get("root_cause")
        ]

        bug_text = " ".join(
            str(value)
            for value in fields
            if pd.notna(value) and str(value).strip()
        )

        if not bug_text:
            continue

        prediction = agent.analyze(error_message=bug_text)

        expected_severity = normalize(
            row.get("severity"),
            SEVERITY_MAPPING
        )

        expected_priority = normalize(
            row.get("priority"),
            PRIORITY_MAPPING
        )

        common = {
            "Bug ID": row.get("bug_id"),
            "Title": row.get("title")
        }

        if expected_severity:
            severity_results.append({
                **common,
                "Expected": expected_severity,
                "Predicted": prediction["severity"]
            })

        if expected_priority:
            priority_results.append({
                **common,
                "Expected": expected_priority,
                "Predicted": prediction["priority"]
            })

    # Severity analysis
    severity_df = pd.DataFrame(severity_results)

    severity_wrong = severity_df[
        severity_df["Expected"] != severity_df["Predicted"]
    ]

    print("\n===== SEVERITY CONFUSION MATRIX =====")
    print(pd.crosstab(
        severity_df["Expected"],
        severity_df["Predicted"],
        rownames=["Expected"],
        colnames=["Predicted"]
    ))

    print("\n===== INCORRECT SEVERITY PREDICTIONS =====")
    print("Total incorrect:", len(severity_wrong))

    print(
        severity_wrong.head(20).to_string(index=False)
        if not severity_wrong.empty
        else "No incorrect predictions."
    )

    # Priority analysis
    priority_df = pd.DataFrame(priority_results)

    priority_wrong = priority_df[
        priority_df["Expected"] != priority_df["Predicted"]
    ]

    print("\n===== PRIORITY CONFUSION MATRIX =====")
    print(pd.crosstab(
        priority_df["Expected"],
        priority_df["Predicted"],
        rownames=["Expected"],
        colnames=["Predicted"]
    ))

    print("\n===== INCORRECT PRIORITY PREDICTIONS =====")
    print("Total incorrect:", len(priority_wrong))

    print(
        priority_wrong.head(20).to_string(index=False)
        if not priority_wrong.empty
        else "No incorrect predictions."
    )

    print("\nP5 records are excluded because the current agent")
    print("does not support P5 priority classification.")

    print("\nError analysis completed.")


if __name__ == "__main__":
    main()
