# Intelligent Bug Diagnosis Platform

## 1. Project Overview

The Intelligent Bug Diagnosis Platform is an AI-assisted software debugging system designed to help developers identify software errors, understand their root causes, and find possible solutions.

The system accepts error messages, source code, stack traces, and log files. It uses semantic similarity to retrieve related historical software defects and provides relevant root-cause information and suggested resolutions.

The main objective is to reduce manual debugging effort and make software error analysis easier for developers.

## 2. Project Objectives

- Identify and analyze software errors.
- Store submitted bug reports.
- Retrieve similar historical software defects.
- Identify possible root causes.
- Recommend potential solutions.
- Provide an easy-to-use debugging interface.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | User interface |
| SQLite | Store submitted bug reports |
| Pandas | Dataset processing |
| Sentence Transformers | Generate text embeddings |
| ChromaDB | Vector database |
| Requests | Collect public bug reports |

**Embedding Model:** all-MiniLM-L6-v2

## 4. System Architecture

The platform follows this workflow:

1. **Bug Submission:** Developers submit error messages, source code, or log files.
2. **Input Processing:** The system validates and processes the submitted information.
3. **Bug Storage:** Bug reports are stored in an SQLite database.
4. **Knowledge Base:** Historical defects from Mozilla, Apache, and Eclipse are collected and standardized.
5. **Embedding Generation:** Sentence Transformers converts bug descriptions into numerical embeddings.
6. **Semantic Search:** ChromaDB retrieves similar historical defects.
7. **Results:** The platform displays similar bugs, their root causes, and suggested resolutions.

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

## 6. Dataset Information

| Dataset | Records |
|---|---:|
| Mozilla Bugzilla | 50 |
| Apache Jira | 50 |
| Eclipse Bugzilla | 100 |
| Local Sample Dataset | 10 |
| **Total** | **210** |

The Eclipse dataset currently contains a sample of 100 records.

## 7. Project Folder Structure

```text
Intelligent-Bug-Diagnosis/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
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
└── knowledge_base/
    ├── fetch_public_bugs.py
    ├── combine_datasets.py
    ├── build_knowledge_base.py
    └── test_search.py
```

Generated ChromaDB files are stored in `knowledge_base/chroma_db/` and excluded from Git.

## 8. Installation and Execution

### Step 1: Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Intelligent-Bug-Diagnosis
```

### Step 2: Create a virtual environment

```bash
python3 -m venv venv
```

### Step 3: Activate the environment

```bash
source venv/bin/activate
```

### Step 4: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Build the historical knowledge base

```bash
python knowledge_base/build_knowledge_base.py
```

### Step 6: Run the application

```bash
streamlit run app.py
```

Open the local URL displayed in the terminal, usually:

`http://localhost:8501`

## 9. Current Project Status

**Milestone 1: Research, Architecture, Bug Submission, and Historical Knowledge Base**

- Research and technical understanding: Completed
- System architecture: Completed
- Bug submission module: Implemented and tested
- Historical defect knowledge base: Built and tested
- Semantic search: Tested successfully

## 10. Future Enhancements

- Integrate a locally running Large Language Model using Ollama.
- Add intelligent root-cause analysis.
- Introduce specialized debugging agents.
- Generate possible code fixes.
- Validate suggested fixes.
- Provide interactive debugging assistance.

## 11. Project Goal

The long-term goal is to develop an intelligent debugging assistant that helps developers understand software errors, identify their root causes, and resolve bugs more efficiently.

**Note:** The features listed under future enhancements are planned work and are not yet implemented in Milestone 1.
