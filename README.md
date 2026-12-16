# Intelligent Bug Diagnosis Platform

**AI-Assisted Software Debugging | Multi-Agent Analysis | Historical Bug Retrieval**

An intelligent software debugging platform that analyzes software errors, identifies probable root causes, locates failure points, and retrieves relevant solutions from historical bug records.

The platform combines rule-based multi-agent analysis, semantic search, a historical defect knowledge base, and interactive dashboards to help developers understand and troubleshoot software issues.

---

## 1. Project Overview

The Intelligent Bug Diagnosis Platform aims to simplify software debugging by helping developers understand errors and identify possible solutions.

Developers can submit error messages, source code, stack traces, and log files. The platform processes the submitted information through specialized agents and searches historical software defects for similar issues.

The system generates:

- Bug severity and priority classification.
- Exception type and failure-point analysis.
- Probable root-cause explanations.
- Similar historical bug reports.
- Duplicate and related issue detection.
- Recommended fixes with supporting evidence.
- Suggested code-fix templates for developer review.

The project uses local machine-learning models, semantic retrieval, and rule-based agents without requiring external AI API keys or Gemini.

## 2. Project Objectives

- Identify and analyze software errors.
- Classify bugs based on severity and priority.
- Identify affected software components.
- Extract exception types and failure locations.
- Store submitted bug reports in SQLite.
- Retrieve similar historical defects using semantic search.
- Investigate probable root causes.
- Identify duplicate or related bug reports.
- Recommend possible fixes using historical resolutions and programming practices.
- Provide an interactive debugging dashboard.
- Expose bug analysis functionality through REST APIs.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Interactive dashboard |
| FastAPI | REST API development |
| Uvicorn | API server |
| SQLite | Storage of submitted bug reports |
| Pandas | Dataset processing and analysis |
| Sentence Transformers | Text embedding generation |
| ChromaDB | Vector database and semantic search |
| Requests | HTTP requests and data collection |
| Pytest | Automated testing |

**Embedding Model:** `all-MiniLM-L6-v2`

The embedding model converts bug descriptions into numerical representations that help retrieve semantically similar historical issues.

## 4. System Architecture

The platform follows a modular architecture consisting of a user interface, API layer, multi-agent analysis system, database, and historical knowledge base.

### System Architecture Diagram

The architecture diagram is available in:

`docs/system_architecture.png`

### Architecture Components

**1. Developer / User Layer**

- Accepts error messages.
- Accepts source code and stack traces.
- Supports TXT, LOG, PY, and JSON file uploads.

**2. Frontend Layer – Streamlit**

- Provides the bug submission interface.
- Displays diagnosis results.
- Shows individual agent analysis.
- Provides analytics and historical bug information.

**3. API Layer – FastAPI**

- Processes incoming API requests.
- Coordinates the bug analysis workflow.
- Provides REST endpoints.
- Returns diagnosis and bug history information.

Streamlit and FastAPI are separate application entry points that provide interfaces to the project's debugging functionality.

**4. Database Layer – SQLite**

- Stores submitted bug reports.
- Stores error messages and source code.
- Stores file information and submission timestamps.
- Maintains bug history.

**5. Knowledge Base and Semantic Retrieval**

- Uses historical Mozilla, Apache, and Eclipse defect records.
- Generates text embeddings using Sentence Transformers.
- Stores vector representations in ChromaDB.
- Retrieves similar historical bugs using semantic similarity.

**6. Multi-Agent Intelligence Layer**

The analysis system consists of five specialized agents:

- Triage Agent.
- Log Analysis Agent.
- Root Cause Agent.
- Duplicate Detection Agent.
- Remediation Agent.

**7. Output Layer**

- Displays bug diagnosis results.
- Shows similar historical defects when available.
- Explains probable root causes.
- Provides recommended fixes and supporting historical evidence.

## 5. Multi-Agent System

The platform uses five specialized agents coordinated through a Multi-Agent Orchestrator.

### 5.1 Triage Agent

Classifies submitted bugs based on severity, priority, and affected software component.

**Responsibilities:**

- Identifies Critical, High, Medium, and Low severity.
- Assigns P1, P2, P3, and P4 priorities.
- Identifies affected components.
- Generates confidence scores and explanations.

### 5.2 Log Analysis Agent

Examines error messages, logs, stack traces, and submitted source code.

**Responsibilities:**

- Identifies exception types.
- Extracts error information.
- Identifies line numbers and method names when available.
- Analyzes probable code paths.
- Provides confidence scores.

### 5.3 Root Cause Agent

Investigates the probable underlying reason behind a software error.

**Responsibilities:**

- Examines identified exceptions.
- Uses failure-point and code-path information.
- Compares relevant historical bug records.
- Generates probable root-cause explanations.
- Provides supporting evidence and confidence scores.

### 5.4 Duplicate Detection Agent

Compares submitted bugs with historical defect records.

**Responsibilities:**

- Retrieves similar historical issues.
- Evaluates semantic similarity.
- Classifies results as Likely Duplicate, Related Issue, New, or Unmatched.
- Helps reduce repeated investigation of similar defects.

### 5.5 Remediation Agent

Recommends possible solutions for identified defects.

**Responsibilities:**

- Retrieves historical bug resolutions.
- Generates general programming recommendations.
- Provides supporting bug IDs when historical evidence is available.
- Displays recommendation confidence and reasoning.
- Generates suggested code-fix templates for supported exceptions.

**Important:** The platform currently recommends possible fixes and generates suggested code templates for developer review. It does not automatically modify source code or guarantee that a recommendation will resolve the defect. Developers should review and test suggested changes before applying them.

## 6. Multi-Agent Orchestration

The Multi-Agent Orchestrator coordinates the execution of the five agents.

Its responsibilities include:

- Passing submitted bug information to the appropriate agents.
- Collecting agent analysis results.
- Sharing relevant findings between agents.
- Handling agent execution failures.
- Combining the analysis into a diagnosis result.

The orchestrator connects individual analysis modules into a single debugging workflow.

## 7. Historical Defect Knowledge Base

The platform uses public historical defect records from Mozilla, Apache, and Eclipse, along with locally prepared sample records.

### Dataset Information

| Dataset | Original Records |
|---|---:|
| Mozilla Bugzilla | 50 |
| Apache Jira | 50 |
| Eclipse Bugzilla | 100 |
| Local Sample Dataset | 10 |
| **Original Total** | **210** |

An additional resolved test record, `TEST-KB-001`, was added through the knowledge-base growth functionality.

**Latest verified indexed count: 211 records.**

The knowledge base can be extended with additional resolved bug records.

### Knowledge Base Workflow

1. Collect and combine historical bug reports.
2. Standardize the dataset.
3. Generate embeddings using `all-MiniLM-L6-v2`.
4. Store embeddings and metadata in ChromaDB.
5. Convert new bug descriptions into embeddings.
6. Retrieve similar historical defects.
7. Use relevant records to support root-cause analysis and remediation recommendations.

## 8. REST API

The platform provides REST API functionality through FastAPI.

### Available Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | API information |
| GET | `/health` | API health check |
| POST | `/analyze-bug` | Analyze submitted bug information |
| GET | `/bug-history` | Retrieve submitted bug history |

### Interactive API Documentation

FastAPI provides Swagger UI for exploring and testing the available endpoints.

**Local development:**

`http://localhost:8000/docs`

**GitHub Codespaces:**

1. Start the FastAPI server.
2. Open the Ports tab in Codespaces.
3. Locate port 8000.
4. Select Open in Browser.
5. Add `/docs` to the forwarded URL to access Swagger UI.

The forwarded URL may change when a Codespace is recreated.

### API Request Example

**POST `/analyze-bug`**

Example JSON request:

```json
{
  "error_message": "IndexError: list index out of range",
  "source_code": "users = ['Alice', 'Bob']\nprint(users[3])",
  "file_content": "",
  "log_text": "",
  "file_name": "example.py"
}
```

The API returns the analysis result and, when the analysis completes successfully, a generated bug ID and submission timestamp.

## 9. Streamlit Dashboard

The Streamlit dashboard provides an interactive interface for using and monitoring the platform.

### Main Dashboard Pages

- **Overview:** Displays platform statistics and recent submissions.
- **Submit Bug:** Accepts error descriptions, source code, and supported file uploads.
- **Bug Diagnosis:** Displays combined analysis and historical solutions.
- **Knowledge Base:** Displays historical records and supports adding resolved bugs.
- **Bug History:** Displays previously submitted bug reports.
- **Triage Agent:** Explains severity and priority classification.
- **Log Analysis Agent:** Displays exception and failure-point analysis.
- **Root Cause Agent:** Explains probable underlying causes.
- **Duplicate Detection Agent:** Displays similar historical issues.
- **Remediation Agent:** Shows suggested fixes and supporting evidence.
- **Defect Pattern Analytics:** Displays patterns and statistics from analyzed reports.
- **System Testing:** Provides the project testing interface.

### Supported Upload Formats

- TXT
- LOG
- PY
- JSON

**Maximum upload size:** 200 MB per file.

## 10. Testing and Validation

The platform includes automated tests using Pytest, along with manual testing through the dashboard and REST API.

### Current Automated Test Results

Latest verified automated test execution:

**18 tests passed.**

Command:

```bash
python -m pytest tests/ -v
```

The automated tests cover:

- Triage Agent classification.
- Log Analysis Agent exception detection.
- Agent accuracy checks.
- Historical dataset validation.
- Multi-agent orchestration.
- Duplicate Detection Agent functionality.
- Remediation Agent functionality.
- Related agent testing.

The project also includes separate testing scripts for individual agent functionality and additional manual testing through the Streamlit dashboard and FastAPI Swagger interface.

### API Testing

The following API operations were successfully tested:

- Bug submission using POST `/analyze-bug`.
- API health verification using GET `/health`.
- Bug history retrieval using GET `/bug-history`.

The health endpoint returned HTTP 200 with a healthy service status.

### Manual Demonstration Scenarios

The following scenarios were tested through the dashboard during development:

| Test Scenario | Identified Error | Historical Match |
|---|---|---|
| User list access | IndexError | BUG002 and TEST-KB-001 |
| Empty list average | ZeroDivisionError | BUG001 |
| Missing configuration file | FileNotFoundError | BUG004 |

A ValueError scenario involving an invalid integer conversion was also tested successfully. The system identified the failure location, generated a probable root cause, and provided suggested fixes.

These tests demonstrated error identification, probable root-cause analysis, historical retrieval, duplicate detection, and remediation recommendations.

Some source-code inputs may not provide an exact failure location. Source-location detection is an area for further improvement.

## 11. Project Folder Structure

```text
Intelligent-Bug-Diagnosis/
│
├── agents/
│   ├── __init__.py
│   ├── triage_agent.py
│   ├── log_analysis_agent.py
│   ├── root_cause_agent.py
│   ├── duplicate_detection_agent.py
│   ├── remediation_agent.py
│   └── orchestrator.py
│
├── database/
│   └── bug_history.db
│
├── datasets/
│   ├── apache_bugs.csv
│   ├── eclipse_bugs.csv
│   ├── mozilla_bugs.csv
│   ├── combined_historical_bugs.csv
│   └── historical_bugs.csv
│
├── docs/
│   └── system_architecture.png
│
├── knowledge_base/
│   ├── build_knowledge_base.py
│   ├── combine_datasets.py
│   ├── fetch_public_bugs.py
│   └── test_search.py
│
├── tests/
│   ├── __init__.py
│   ├── analyze_misclassifications.py
│   ├── inspect_dataset.py
│   ├── test_agent_accuracy.py
│   ├── test_duplicate_detection.py
│   ├── test_historical_accuracy.py
│   ├── test_log_analysis.py
│   ├── test_orchestration.py
│   ├── test_remediation.py
│   ├── test_root_cause.py
│   └── test_triage.py
│
├── .streamlit/
│   └── config.toml
│
├── app.py
├── api.py
├── requirements.txt
├── README.md
└── .gitignore
```

Generated databases, virtual environments, caches, and ChromaDB storage are maintained separately and should not be committed unnecessarily.

The structure above represents the main project files; additional files may be present in the repository.

## 12. Installation and Execution

### Prerequisites

- Python 3.12 recommended.
- Git.
- GitHub Codespaces or a local development environment.

### Step 1: Clone the Repository

```bash
git clone https://github.com/ushasri28/Intelligent-Bug-Diagnosis.git
cd Intelligent-Bug-Diagnosis
```

### Step 2: Create and Activate Virtual Environment

```bash
python -m venv .venv
```

**Activate on Linux or macOS:**

```bash
source .venv/bin/activate
```

### Step 3: Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 4: Build the Historical Knowledge Base

If the ChromaDB index has not already been created:

```bash
python -m knowledge_base.build_knowledge_base
```

### Step 5: Run the Streamlit Dashboard

```bash
python -m streamlit run app.py
```

### Step 6: Run the REST API

Open another terminal with the virtual environment activated:

```bash
uvicorn api:app --reload
```

The API will be available locally at:

`http://localhost:8000`

Swagger documentation:

`http://localhost:8000/docs`

In GitHub Codespaces, use the Ports tab to open the forwarded application URLs.

### Step 7: Run Automated Tests

```bash
python -m pytest tests/ -v
```

**Note:** The first run may download the embedding model. The historical knowledge base must also be initialized before using semantic retrieval in a fresh environment.

## 13. Current Limitations

- Severity and priority classification depend on rule-based patterns and may require further tuning.
- Source-code failure-point identification is not available for every input.
- Root-cause explanations are probable diagnoses rather than guaranteed conclusions.
- Historical retrieval quality depends on the available dataset and similarity thresholds.
- Recommended fixes require developer review and testing.
- Suggested code-fix templates are available only for supported exception types.
- Automatic source-code modification is not implemented.
- Confidence scores are rule-based estimates and should not be interpreted as statistically calibrated probabilities.

## 14. Future Enhancements

- Improve severity and priority classification accuracy.
- Expand the historical defect dataset.
- Improve source-code failure-point detection.
- Enhance semantic duplicate detection.
- Generate more context-aware remediation suggestions.
- Introduce safe, optional automated code-fix assistance.
- Add code validation and regression testing.
- Improve analytics and debugging reports.
- Explore local LLM integration without relying on external API keys.

## 15. Project Status

The project currently includes:

- Bug submission and storage.
- Historical defect knowledge base.
- Five specialized analysis agents.
- Multi-agent orchestration.
- Semantic historical bug retrieval.
- Duplicate detection and remediation recommendations.
- Suggested code-fix templates for supported errors.
- Streamlit dashboard and analytics.
- FastAPI REST endpoints.
- Automated testing.

### Latest Verified Results

| Project Component | Status |
|---|---|
| Indexed historical bug records | 211 |
| Implemented agents | 5 |
| Automated tests passed | 18 |
| Manual demonstration scenarios | 3 reported |
| API health check | Passed |
| Bug submission and history API | Tested |
| Dashboard | Tested |
| GitHub repository | Synchronized |
| Public deployment | Pending |

The project has completed its core development and testing activities. Final documentation review, project presentation preparation, and deployment remain part of the completion process.

---

**Intelligent Bug Diagnosis Platform**

*AI-Assisted Software Debugging | Multi-Agent Analysis | Historical Bug Retrieval*