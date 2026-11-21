# 🐞 Intelligent Bug Diagnosis Platform

**AI-Assisted Software Debugging | Multi-Agent Analysis | Historical Bug Retrieval**

An intelligent software debugging platform that analyzes software errors, identifies possible failure points, and retrieves relevant solutions from historical bug records using multi-agent analysis and semantic search.

---

## 1. Project Overview

The Intelligent Bug Diagnosis Platform is designed to help developers identify software errors, understand their possible causes, and find relevant solutions.

The system accepts error messages, source code, stack traces, and log files. It uses specialized rule-based agents to analyze errors and ChromaDB-based semantic search to retrieve similar historical software defects.

The platform combines multi-agent analysis, historical defect retrieval, and an interactive dashboard to simplify software debugging.

The main objective is to reduce manual debugging effort and make software error analysis easier for developers.

## 2. Project Objectives

- Identify and analyze software errors.
- Classify bugs based on severity and priority.
- Identify affected software components.
- Extract exception types and stack-trace information.
- Store submitted bug reports.
- Retrieve similar historical software defects.
- Display possible root causes and suggested resolutions from historical records.
- Provide an interactive debugging interface.
- Expose bug analysis functionality through REST APIs.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Interactive user interface |
| FastAPI | REST API development |
| Uvicorn | API server |
| SQLite | Store submitted bug reports |
| Pandas | Dataset processing and analysis |
| Sentence Transformers | Generate text embeddings |
| ChromaDB | Vector database and semantic search |
| Requests | Collect public bug reports |
| Pytest | Automated testing |

**Embedding Model:** `all-MiniLM-L6-v2`

## 4. System Architecture

The platform follows a modular architecture consisting of a frontend, backend API, database, historical knowledge base, and multi-agent intelligence layer.

### System Architecture Diagram

![Intelligent Bug Diagnosis Platform System Architecture](docs/system_architecture.png)

### Architecture Components

**1. Developer / User Layer**
- Accepts error messages.
- Accepts source code.
- Accepts stack traces.
- Supports log and file uploads.

**2. Frontend Layer – Streamlit**
- Provides the bug submission interface.
- Displays diagnosis results.
- Provides dashboard statistics.
- Displays historical bug records.

**3. Backend / API Layer – Python and FastAPI**
- Processes incoming requests.
- Coordinates application modules.
- Manages data flow.
- Connects the frontend with the analysis system.

**4. Database Layer – SQLite**
- Stores bug IDs.
- Stores submitted reports.
- Maintains diagnosis history.

**5. Knowledge Base and RAG Pipeline**
- Uses historical Mozilla, Apache, and Eclipse defect records.
- Processes and generates embeddings.
- Stores vector representations in ChromaDB.
- Retrieves similar historical bugs using semantic search.

**6. AI Intelligence Layer**
- Triage Agent classifies bug severity and priority.
- Log Analysis Agent extracts exception and stack-trace information.
- Multi-Agent Orchestrator coordinates the agents.

**7. Output Layer**
- Displays diagnosis reports.
- Shows similar historical bugs.
- Provides historical root causes and suggested resolutions.

**Note:** The architecture illustration also shows planned enhancements such as local LLM integration, root-cause generation, duplicate detection, remediation, corrected-code generation, interactive debugging chat, and code validation. These are not all implemented in the current version.

## 5. Implemented Modules – Milestone 1

### Module 1: Research and Technical Understanding

- Studied software defect analysis.
- Understood Retrieval-Augmented Generation (RAG).
- Studied semantic similarity and embeddings.
- Selected the project technology stack.

### Module 2: System Architecture

- Designed the system architecture.
- Identified the main modules.
- Defined the workflow and data storage structure.

### Module 3: Bug Submission Module

- Accepts error messages.
- Accepts source code.
- Supports TXT, LOG, PY, and JSON file uploads.
- Generates a unique bug ID.
- Stores submitted reports in SQLite.
- Displays previous bug submissions.

### Module 4: Historical Defect Knowledge Base

- Collected public Mozilla, Apache, and Eclipse defect records.
- Combined and standardized 210 records.
- Generated embeddings using Sentence Transformers.
- Indexed the records in ChromaDB.
- Tested semantic retrieval using sample error queries.

## 6. Implemented Modules – Milestone 2

### Module 1: Triage Agent

The Triage Agent analyzes submitted bug information using rule-based classification.

Responsibilities:
- Classifies bug severity.
- Assigns bug priority.
- Identifies affected software components.
- Provides confidence scores.
- Generates classification explanations.

### Module 2: Log Analysis Agent

The Log Analysis Agent analyzes error messages and stack traces.

Responsibilities:
- Identifies exception types.
- Extracts error messages.
- Identifies failure-point file names.
- Extracts line numbers and method names.
- Identifies probable code paths.
- Provides confidence scores.

### Module 3: Multi-Agent Orchestrator

The Multi-Agent Orchestrator coordinates the Triage Agent and Log Analysis Agent.

Responsibilities:
- Runs both agents.
- Collects their analysis results.
- Handles agent execution failures.
- Reports completed, partial, or failed analysis status.

### Module 4: Historical Bug Retrieval

- Generates embeddings for submitted bug information.
- Searches historical bug records using ChromaDB.
- Retrieves similar historical defects.
- Displays similarity scores.
- Provides historical root-cause information and suggested resolutions.

### Module 5: FastAPI Integration

The platform provides REST API endpoints for bug analysis and bug history.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | API information |
| GET | `/health` | Health check |
| POST | `/analyze-bug` | Analyze a submitted bug |
| GET | `/bug-history` | Retrieve submitted bug history |

Interactive API documentation is available through Swagger UI.

### Module 6: Interactive Dashboard

The Streamlit dashboard provides five main pages:

- **Overview:** Displays project statistics and recent submissions.
- **Submit Bug:** Accepts errors, source code, and uploaded files.
- **Bug Diagnosis:** Displays multi-agent analysis and similar historical bugs.
- **Knowledge Base:** Displays and searches historical bug records.
- **Bug History:** Displays and searches previously submitted bug reports.

## 7. Dataset Information

| Dataset | Records |
|---|---:|
| Mozilla Bugzilla | 50 |
| Apache Jira | 50 |
| Eclipse Bugzilla | 100 |
| Local Sample Dataset | 10 |
| **Total** | **210** |

The Eclipse dataset currently contains a sample of 100 records.

## 8. Project Folder Structure

```text
Intelligent-Bug-Diagnosis/
│
├── app.py
├── api.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── agents/
│   ├── triage_agent.py
│   └── log_analysis_agent.py
│
├── schemas/
│
├── tests/
│   ├── test_triage.py
│   ├── test_log_analysis.py
│   ├── test_orchestration.py
│   ├── test_historical_accuracy.py
│   └── test_agent_accuracy.py
│
├── database/
│   └── bug_history.db
│
├── datasets/
│   ├── historical_bugs.csv
│   ├── mozilla_bugs.csv
│   ├── apache_bugs.csv
│   ├── eclipse_bugs.csv
│   └── combined_historical_bugs.csv
│
├── docs/
│   └── system_architecture.png
│
└── knowledge_base/
    ├── fetch_public_bugs.py
    ├── combine_datasets.py
    ├── build_knowledge_base.py
    ├── test_search.py
    └── chroma_db/
```

Generated ChromaDB files and local database files are excluded from Git where appropriate.

## 9. Installation and Execution

### Step 1: Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Intelligent-Bug-Diagnosis
```

### Step 2: Create a virtual environment

```bash
python3 -m venv .venv
```

### Step 3: Activate the environment

For macOS/Linux:

```bash
source .venv/bin/activate
```

### Step 4: Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Alternatively, using uv:

```bash
uv pip install -r requirements.txt
```

### Step 5: Build the historical knowledge base

```bash
python knowledge_base/build_knowledge_base.py
```

### Step 6: Run the Streamlit dashboard

```bash
streamlit run app.py
```

Open the local URL displayed in the terminal, usually:

`http://localhost:8501`

### Step 7: Run the FastAPI server

Open another terminal and execute:

```bash
uvicorn api:app --host 0.0.0.0 --port 8000 --reload
```

API documentation:

`http://localhost:8000/docs`

### Step 8: Run automated tests

```bash
python -m pytest tests/ -v
```

## 10. Testing and Validation

The project includes automated tests for the agents, orchestration, and historical analysis.

**Latest recorded automated test results:**

| Test Module | Passed |
|---|---:|
| Triage Agent | 4 |
| Log Analysis Agent | 4 |
| Multi-Agent Orchestration | 1 |
| Historical Accuracy | 1 |
| Agent Accuracy | 8 |
| **Total** | **18/18** |

Additional validation includes:

- Manual testing of bug submissions.
- Exception-type identification.
- Stack-trace extraction.
- Historical similarity retrieval.
- Dashboard page testing.
- FastAPI endpoint testing.
- Knowledge Base search across all 210 historical records.
- Bug History search and retrieval.

The reported 100% agent accuracy applies to the limited fixed test cases, not generalized performance on arbitrary software defects.

## 11. Current Project Status

### Milestone 1: Research, Architecture, Bug Submission, and Historical Knowledge Base

- Research and technical understanding: Completed.
- System architecture: Completed.
- Bug submission module: Implemented and tested.
- Historical defect knowledge base: Built and tested.
- Semantic search: Implemented and tested.

### Milestone 2: Multi-Agent Bug Analysis and API Integration

- Triage Agent: Implemented and tested.
- Log Analysis Agent: Implemented and tested.
- Multi-Agent Orchestrator: Implemented and tested.
- Historical bug retrieval integration: Implemented and tested.
- FastAPI integration: Implemented and tested.
- Streamlit dashboard integration: Implemented and tested.
- Automated test suite: 18 tests passed.
- Manual dashboard testing: Completed.

## 12. Current Limitations

- The agents currently use rule-based analysis.
- Historical root causes and resolutions are retrieved from existing bug records; they are not newly generated by an LLM.
- Historical similarity results depend on the quality and coverage of the available dataset.
- Agent accuracy on a small fixed test set does not guarantee the same accuracy on real-world software defects.
- The historical dataset contains records from different sources and may have inconsistent labels.

## 13. Future Enhancements

- Integrate a locally running Large Language Model using Ollama.
- Add LLM-based root-cause explanations.
- Introduce specialized debugging agents.
- Implement Retrieval-Augmented Generation (RAG) for contextual explanations.
- Develop duplicate bug detection.
- Generate possible code fixes.
- Validate suggested fixes through automated testing.
- Provide interactive debugging assistance.
- Improve classification accuracy using larger and more standardized datasets.
- Explore optional Docker-based code validation.

## 14. Project Goal

The long-term goal is to develop an intelligent debugging assistant that combines multi-agent analysis, historical defect retrieval, and language-model-based reasoning to help developers understand software errors, identify their root causes, and resolve bugs more efficiently.
