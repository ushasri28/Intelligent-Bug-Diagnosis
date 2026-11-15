
import requests
import pandas as pd
import os

# Dataset output folder
os.makedirs("datasets", exist_ok=True)

# Common dataset columns
COLUMNS = [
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


# --------------------------------------------------
# 1. FETCH MOZILLA BUG REPORTS
# --------------------------------------------------

def fetch_mozilla_bugs():

    print("\nFetching Mozilla Bugzilla reports...")

    api_url = "https://bugzilla.mozilla.org/rest/bug"

    params = {
        "product": "Firefox",
        "limit": 50,
        "include_fields": (
            "id,summary,status,resolution,product,"
            "component,severity,priority,creation_time"
        )
    }

    try:
        response = requests.get(
            api_url,
            params=params,
            timeout=30
        )

        response.raise_for_status()

        bugs = response.json().get("bugs", [])

        records = []

        for bug in bugs:

            bug_id = bug.get("id", "")

            records.append({
                "bug_id": "MOZ-" + str(bug_id),
                "title": bug.get("summary", ""),
                "description": "",
                "root_cause": "",
                "resolution": bug.get("resolution", ""),
                "status": bug.get("status", ""),
                "product": bug.get("product", ""),
                "component": bug.get("component", ""),
                "severity": bug.get("severity", ""),
                "priority": bug.get("priority", ""),
                "source": "Mozilla Bugzilla",
                "source_url": (
                    "https://bugzilla.mozilla.org/show_bug.cgi?id="
                    + str(bug_id)
                )
            })

        df = pd.DataFrame(records, columns=COLUMNS)

        df.to_csv(
            "datasets/mozilla_bugs.csv",
            index=False
        )

        print("Mozilla collection completed!")
        print("Total records:", len(df))

    except requests.exceptions.RequestException as e:
        print("Mozilla API error:", e)

    except Exception as e:
        print("Mozilla processing error:", e)


# --------------------------------------------------
# 2. FETCH APACHE JIRA ISSUES
# --------------------------------------------------

def fetch_apache_bugs():

    print("\nFetching Apache Jira issues...")

    api_url = "https://issues.apache.org/jira/rest/api/2/search"

    params = {
        "jql": "project = SPARK ORDER BY created DESC",
        "startAt": 0,
        "maxResults": 50,
        "fields": (
            "summary,description,status,resolution,"
            "project,components,priority,created"
        )
    }

    try:
        response = requests.get(
            api_url,
            params=params,
            headers={"Accept": "application/json"},
            timeout=30
        )

        response.raise_for_status()

        issues = response.json().get("issues", [])

        records = []

        for issue in issues:

            fields = issue.get("fields", {})

            description = fields.get("description") or ""

            if not isinstance(description, str):
                description = str(description)

            resolution = fields.get("resolution")

            if resolution:
                resolution = resolution.get("name", "")
            else:
                resolution = ""

            components = fields.get("components") or []

            records.append({
                "bug_id": "APACHE-" + issue.get("key", ""),
                "title": fields.get("summary", ""),
                "description": description,
                "root_cause": "",
                "resolution": resolution,
                "status": (
                    fields.get("status") or {}
                ).get("name", ""),
                "product": (
                    fields.get("project") or {}
                ).get("name", ""),
                "component": ", ".join(
                    item.get("name", "")
                    for item in components
                ),
                "severity": "",
                "priority": (
                    fields.get("priority") or {}
                ).get("name", ""),
                "source": "Apache Jira",
                "source_url": (
                    "https://issues.apache.org/jira/browse/"
                    + issue.get("key", "")
                )
            })

        df = pd.DataFrame(records, columns=COLUMNS)

        df.to_csv(
            "datasets/apache_bugs.csv",
            index=False
        )

        print("Apache collection completed!")
        print("Total records:", len(df))

    except requests.exceptions.RequestException as e:
        print("Apache API error:", e)

    except Exception as e:
        print("Apache processing error:", e)


# --------------------------------------------------
# 3. MAIN EXECUTION
# --------------------------------------------------

if __name__ == "__main__":

    print("=" * 50)
    print("HISTORICAL BUG DATA COLLECTION")
    print("=" * 50)

    fetch_mozilla_bugs()

    fetch_apache_bugs()

    print("\nData collection process finished.")

    print("\nGenerated files:")

    for file in [
        "datasets/mozilla_bugs.csv",
        "datasets/apache_bugs.csv"
    ]:
        if os.path.exists(file):
            print(file)
