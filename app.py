import json
import streamlit as st
import sqlite3
import os
import uuid
import chromadb
import pandas as pd
import re
import subprocess
import sys

from datetime import datetime
from sentence_transformers import SentenceTransformer
from agents.orchestrator import BugOrchestrator


# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Intelligent Bug Diagnosis Platform",
    page_icon="🐞",
    layout="wide",
    initial_sidebar_state="expanded"
)

SQLITE_PATH = "database/bug_history.db"
DB_PATH = SQLITE_PATH
CHROMA_PATH = "knowledge_base/chroma_db"

os.makedirs("database", exist_ok=True)


# ==================================================
# 2. PREMIUM LIGHT THEME - CUSTOM CSS
# ==================================================

st.markdown("""
<style>
:root {
    --navy: #14213d;
    --blue: #2563eb;
    --blue-dark: #1d4ed8;
    --ink: #172033;
    --muted: #64748b;
    --line: #e5eaf2;
    --surface: #ffffff;
    --canvas: #f4f7fc;
}

.stApp {
    background: var(--canvas);
    color: var(--ink);
}

.block-container {
    max-width: 1500px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* Premium navy sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #14213d 0%, #1e3155 100%);
    border-right: 1px solid #263b60;
}

[data-testid="stSidebar"] * {
    color: #eef4ff;
}

[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
    color: #bdcbe0;
}

[data-testid="stSidebar"] hr {
    border-color: rgba(255,255,255,.18);
}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    border-radius: 10px;
    padding: 7px 10px;
    transition: background .2s ease;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: rgba(255,255,255,.10);
}

[data-testid="stSidebar"] [data-testid="stAlert"] {
    background: rgba(255,255,255,.10);
    border: 1px solid rgba(255,255,255,.16);
}

[data-testid="stSidebar"] [data-testid="stAlert"] p {
    color: #eef4ff;
}

/* Page heading */
.main-title {
    color: var(--navy);
    font-size: clamp(1.7rem, 2.5vw, 2.25rem);
    font-weight: 800;
    letter-spacing: -0.8px;
    line-height: 1.2;
}

.subtitle {
    color: var(--muted);
    font-size: 1rem;
    margin-top: 8px;
    line-height: 1.6;
}

.section-title {
    color: var(--navy);
    font-size: 1.55rem;
    font-weight: 750;
    letter-spacing: -0.4px;
    margin-top: 12px;
}

/* Metric cards */
.metric-card {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 16px;
    padding: 23px 24px;
    min-height: 132px;
    box-shadow: 0 5px 18px rgba(20, 33, 61, .055);
    transition: transform .2s ease, box-shadow .2s ease;
}

.metric-card:hover {
    transform: translateY(-3px);
    box-shadow: 0 10px 24px rgba(20, 33, 61, .09);
}

.metric-label {
    color: var(--muted);
    font-size: .9rem;
    font-weight: 600;
}

.metric-value {
    color: var(--blue);
    font-size: 2rem;
    font-weight: 850;
    letter-spacing: -1px;
    margin-top: 12px;
}

/* Streamlit metric widgets */
[data-testid="stMetric"] {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 14px;
    padding: 16px 18px;
    box-shadow: 0 4px 14px rgba(20, 33, 61, .04);
}

[data-testid="stMetricLabel"] {
    color: var(--muted);
}

[data-testid="stMetricValue"] {
    color: var(--navy);
    font-weight: 800;
}

/* Buttons */
div.stButton > button,
div.stFormSubmitButton > button {
    background: linear-gradient(135deg, var(--blue), #3b82f6);
    color: #ffffff;
    border: 0;
    border-radius: 10px;
    min-height: 42px;
    font-weight: 700;
    box-shadow: 0 4px 10px rgba(37, 99, 235, .18);
    transition: all .2s ease;
}

div.stButton > button:hover,
div.stFormSubmitButton > button:hover {
    background: var(--blue-dark);
    color: #ffffff;
    border: 0;
    transform: translateY(-1px);
}

/* Inputs */
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stSelectbox"] > div > div,
[data-testid="stFileUploader"] section {
    background: #ffffff;
    border: 1px solid #dce4f0;
    border-radius: 10px;
}

[data-testid="stTextInput"] input:focus,
[data-testid="stTextArea"] textarea:focus {
    border-color: var(--blue);
    box-shadow: 0 0 0 2px rgba(37, 99, 235, .12);
}

/* Expanders, containers and tables */
div[data-testid="stExpander"] {
    background: #ffffff;
    border: 1px solid var(--line);
    border-radius: 13px;
    box-shadow: 0 3px 12px rgba(20, 33, 61, .035);
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    border-color: var(--line);
    border-radius: 13px;
    background: rgba(255,255,255,.72);
}

div[data-testid="stDataFrame"] {
    background: #ffffff;
    border: 1px solid var(--line);
    border-radius: 12px;
    overflow: hidden;
}

/* Alerts and progress bars */
[data-testid="stAlert"] {
    border-radius: 11px;
}

[data-testid="stProgressBar"] > div > div {
    background: var(--blue);
    border-radius: 20px;
}

/* Divider and small text */
hr {
    border-color: var(--line);
}

.stCaption, [data-testid="stCaptionContainer"] {
    color: var(--muted);
}

@media (max-width: 768px) {
    .block-container {
        padding: 1.2rem 1rem 2rem;
    }

    .metric-card {
        padding: 17px;
        min-height: 110px;
    }
}
</style>
""", unsafe_allow_html=True)


# ==================================================
# 3. DATABASE FUNCTIONS
# ==================================================


def get_connection():
    return sqlite3.connect(SQLITE_PATH)


def initialize_database():

    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS bug_reports (
            bug_id TEXT PRIMARY KEY,
            error_message TEXT,
            source_code TEXT,
            file_name TEXT,
            file_content TEXT,
            submitted_at TEXT
        )
    """)

    # Add analysis columns without deleting existing reports
    existing_columns = {
        row[1]
        for row in conn.execute(
            "PRAGMA table_info(bug_reports)"
        ).fetchall()
    }

    new_columns = {
        "severity": "TEXT",
        "priority": "TEXT",
        "affected_component": "TEXT",
        "exception_type": "TEXT",
        "root_cause": "TEXT",
        "duplicate_status": "TEXT",
        "recommendations": "TEXT",
        "analysis_status": "TEXT"
    }

    for column, data_type in new_columns.items():
        if column not in existing_columns:
            conn.execute(
                f"ALTER TABLE bug_reports ADD COLUMN {column} {data_type}"
            )

    conn.commit()
    conn.close()


def save_bug(error, code, file_name, file_content):

    bug_id = str(uuid.uuid4())[:8]

    submitted_at = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    conn = get_connection()

    conn.execute("""
        INSERT INTO bug_reports (
            bug_id,
            error_message,
            source_code,
            file_name,
            file_content,
            submitted_at
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        bug_id,
        error,
        code,
        file_name,
        file_content,
        submitted_at
    ))

    conn.commit()
    conn.close()

    return bug_id, submitted_at

def save_bug(error, code, file_name, file_content):

    bug_id = str(uuid.uuid4())[:8]

    submitted_at = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    conn = get_connection()

    conn.execute("""
        INSERT INTO bug_reports (
            bug_id,
            error_message,
            source_code,
            file_name,
            file_content,
            submitted_at
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        bug_id,
        error,
        code,
        file_name,
        file_content,
        submitted_at
    ))

    conn.commit()
    conn.close()

    return bug_id, submitted_at


def get_bug_history():

    conn = get_connection()

    records = conn.execute("""
        SELECT bug_id, error_message, source_code,
               file_name, file_content, submitted_at
        FROM bug_reports
        ORDER BY submitted_at DESC
    """).fetchall()

    conn.close()

    return records


# ==================================================
# 4. AI MODEL AND CHROMADB
# ==================================================

@st.cache_resource
def load_model():

    return SentenceTransformer(
        "all-MiniLM-L6-v2"
    )


@st.cache_resource
def load_collection():

    client = chromadb.PersistentClient(
        path=CHROMA_PATH
    )

    return client.get_collection(
        name="historical_bugs"
    )


@st.cache_resource
def load_orchestrator():

    return BugOrchestrator()

def add_resolved_bug_to_kb(
    bug_id,
    title,
    description,
    root_cause,
    resolution,
    component,
    severity,
    confirmed_fix
):

    # 1. Validate required information
    required_fields = {
        "Bug ID": bug_id,
        "Title": title,
        "Description": description,
        "Root Cause": root_cause,
        "Resolution": resolution
    }

    for field, value in required_fields.items():
        if not value or not value.strip():
            return False, f"{field} cannot be empty."

    if not confirmed_fix:
        return False, "Only bugs with confirmed fixes can be added."

    # 2. Connect to existing knowledge base
    collection = load_collection()

    # 3. Prevent duplicate bug IDs
    existing = collection.get(
        ids=[bug_id.strip()]
    )

    if existing["ids"]:
        return False, "This Bug ID already exists in the knowledge base."

    # 4. Extract exception type
    import re

    exception_pattern = (
        r"\b([A-Za-z_][A-Za-z0-9_]*"
        r"(?:Error|Exception))\b"
    )

    exception_matches = re.findall(
        exception_pattern,
        title + " " + description + " " + root_cause
    )

    exception_type = (
        exception_matches[0]
        if exception_matches else "Unknown"
    )

    # 5. Prepare searchable document
    document = ". ".join([
        f"Bug: {title.strip()}",
        f"Problem: {description.strip()}",
        f"Exception Type: {exception_type}",
        f"Root Cause: {root_cause.strip()}",
        f"Resolution: {resolution.strip()}",
        f"Component: {component}",
        f"Severity: {severity}"
    ])

    # 6. Generate embedding using existing model
    model = load_model()

    embedding = model.encode(
        [document],
        normalize_embeddings=True
    ).tolist()

    # 7. Prepare metadata
    metadata = {
        "bug_id": bug_id.strip(),
        "title": title.strip()[:500],
        "root_cause": root_cause.strip()[:1000],
        "resolution": resolution.strip()[:1000],
        "exception_type": exception_type,
        "product": "User Submitted",
        "component": component,
        "severity": severity,
        "source": "User Verified",
        "source_url": ""
    }

    # 8. Add without deleting existing records
    collection.add(
        ids=[bug_id.strip()],
        documents=[document],
        embeddings=embedding,
        metadatas=[metadata]
    )

    return True, "Resolved bug successfully added to the knowledge base."
def search_similar_bugs(query):

    import re

    if not query or not query.strip():
        return []

    model = load_model()
    collection = load_collection()

    if collection.count() == 0:
        return []

    exception_match = re.search(
        r"\b([A-Za-z_][A-Za-z0-9_]*(?:Error|Exception))\b",
        query
    )

    query_exception = (
        exception_match.group(1)
        if exception_match
        else "Unknown"
    )

    category_mapping = {
        "TypeError": "Type error",
        "SyntaxError": "Syntax error",
        "IndexError": "Index out of range",
        "ZeroDivisionError": "Division by zero",
        "FileNotFoundError": "File not found",
        "KeyError": "Missing key error",
        "MemoryError": "Memory error",
        "ConnectionError": "Connection timeout"
    }

    expected_category = category_mapping.get(
        query_exception,
        None
    )

    error_lines = [
        line.strip()
        for line in query.splitlines()
        if re.search(
            r"\b[A-Za-z_][A-Za-z0-9_]*(?:Error|Exception):",
            line
        )
    ]

    error_message = (
        error_lines[-1]
        if error_lines
        else query[:500]
    )

    search_text = (
        f"Exception Type: {query_exception}. "
        f"Bug Category: {expected_category or 'Unknown'}. "
        f"Error: {error_message}"
    )

    embedding = model.encode(
        [search_text],
        normalize_embeddings=True
    ).tolist()

    results = collection.query(
        query_embeddings=embedding,
        n_results=min(20, collection.count()),
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    similar_bugs = []

    for i in range(len(results["ids"][0])):

        metadata = results["metadatas"][0][i] or {}
        document = results["documents"][0][i] or ""

        distance = float(results["distances"][0][i])

        similarity = max(
            0.0,
            min(100.0, (1.0 - distance) * 100.0)
        )

        historical_exception = metadata.get(
            "exception_type",
            "Unknown"
        )

        if query_exception != "Unknown":

            if historical_exception != "Unknown":

                if historical_exception.lower() != query_exception.lower():
                    continue

            elif not expected_category:
                continue

        category_match = False

        if expected_category:
            category_match = (
                expected_category.lower() in document.lower()
            )

        if expected_category and not category_match:
            continue

        if similarity < 60:
            continue

        similar_bugs.append({
            "bug_id": results["ids"][0][i],
            "details": document,
            "root_cause": metadata.get(
                "root_cause",
                "Not available"
            ),
            "resolution": metadata.get(
                "resolution",
                "Not available"
            ),
            "exception_type": historical_exception,
            "distance": round(distance, 4),
            "similarity": round(similarity, 2)
        })

    similar_bugs.sort(
        key=lambda bug: bug["similarity"],
        reverse=True
    )

    return similar_bugs[:3]


# ==================================================
# 5. INITIALIZE APPLICATION
# ==================================================

initialize_database()

if "diagnosis_results" not in st.session_state:
    st.session_state.diagnosis_results = None

if "last_bug" not in st.session_state:
    st.session_state.last_bug = None


# ==================================================
# 6. SIDEBAR NAVIGATION
# ==================================================

with st.sidebar:

    st.markdown("## 🐞 Bug Intelligence")
    st.caption("AI-Assisted Software Debugging")

    st.divider()

    
    page = st.radio(
        "NAVIGATION",
        [
            "Overview",
            "Submit Bug",
            "Bug Diagnosis",
            "Knowledge Base",
            "Bug History",
    
            "Triage Agent",
            "Log Analysis Agent",
            "Root Cause Agent",
            "Duplicate Detection Agent",
            "Remediation Agent",
    
            "Defect Pattern Analytics",
            "System Testing"
        ],
        label_visibility="collapsed"
)


    st.divider()
    st.markdown("### SYSTEM STATUS")

    st.markdown("""
        <div style="
            background-color: #dcfce7;
            border-left: 5px solid #16a34a;
            border-radius: 9px;
            padding: 15px;
            margin-bottom: 12px;
            color: #166534;
            font-weight: 700;
        ">
            🟢 Application Active
        </div>

        <div style="
            background-color: #dbeafe;
            border-left: 5px solid #2563eb;
            border-radius: 9px;
            padding: 15px;
            margin-bottom: 12px;
            color: #1e40af;
            font-weight: 700;
        ">
            🔵 SQLite Database Connected
        </div>
    """, unsafe_allow_html=True)

    st.caption("Version 2.0 | Development Preview")
    



# ==================================================
# 7. HEADER
# ==================================================

st.markdown(
    '<div class="main-title">'
    'Intelligent Bug Diagnosis Platform'
    '</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Analyze software errors, discover root causes, '
    'and retrieve solutions from historical bug records.'
    '</div>',
    unsafe_allow_html=True
)

st.divider()

# ==================================================
# 8. OVERVIEW PAGE
# ==================================================


if page == "Overview":

    records = get_bug_history()
    total_bugs = len(records)

    try:
        collection = load_collection()
        knowledge_count = collection.count()
    except Exception:
        knowledge_count = 0

    # Dashboard Header
    st.markdown("""
        <div style="margin-bottom:25px;">
            <div style="font-size:13px;color:#64748b;font-weight:700;
                        letter-spacing:1.5px;">
                WORKSPACE / OVERVIEW
            </div>
            <div style="font-size:30px;font-weight:800;color:#14213d;
                        margin-top:6px;">
                System Dashboard
            </div>
            <div style="color:#64748b;margin-top:6px;">
                Monitor your intelligent software debugging platform.
            </div>
        </div>
    """, unsafe_allow_html=True)

    # Analytics
    st.markdown("### 📊 Platform Analytics")

    col1, col2, col3, col4 = st.columns(4)

    metrics = [
        (col1, "TOTAL BUG REPORTS", total_bugs, "🐞"),
        (col2, "KNOWLEDGE RECORDS", knowledge_count, "📚"),
        (col3, "DIAGNOSIS ENGINE", "ACTIVE", "🤖"),
        (col4, "ANALYSIS AGENTS", "05", "🧠")
    ]

    for col, label, value, icon in metrics:
        with col:
            st.markdown(f"""
                <div class="metric-card" style="min-height:130px;">
                    <div style="font-size:24px;">{icon}</div>
                    <div class="metric-label" style="margin-top:10px;">
                        {label}
                    </div>
                    <div class="metric-value" style="font-size:27px;">
                        {value}
                    </div>
                </div>
            """, unsafe_allow_html=True)

    st.write("")

    # Main Dashboard
    left, right = st.columns([1.5, 1])

    with left:

        st.markdown("### 📈 Bug Activity")

        if records:

            activity_df = pd.DataFrame({
                "Submission": list(range(1, len(records) + 1)),
                "Bug Reports": [1] * len(records)
            })

            st.bar_chart(
                activity_df.set_index("Submission"),
                height=230
            )

        else:
            st.info("Bug activity will appear here after your first submission.")

        st.markdown("### 📋 Recent Bug Reports")

        if records:

            for record in records[:5]:

                with st.container(border=True):

                    col_a, col_b = st.columns([3, 1])

                    with col_a:
                        st.markdown(f"**Bug ID:** `{record[0]}`")

                    with col_b:
                        st.caption("Recent report")

                    st.write(
                        record[1] or "No error message provided"
                    )

                    st.caption(f"🕒 {record[5]}")

        else:
            st.info("No bug reports submitted yet.")

    with right:

        st.markdown("### 🧠 Intelligent Agent Network")

        agents = [
            ("01", "Triage Agent",
             "Severity and priority classification"),
            ("02", "Log Analysis Agent",
             "Exception and failure analysis"),
            ("03", "Root Cause Agent",
             "Potential root cause identification"),
            ("04", "Duplicate Detection",
             "Historical issue comparison"),
            ("05", "Remediation Agent",
             "Fix recommendations")
        ]

        for number, name, description in agents:

            st.markdown(f"""
                <div style="
                    background:white;
                    border:1px solid #e5eaf2;
                    border-radius:12px;
                    padding:14px;
                    margin-bottom:10px;
                    box-shadow:0 3px 10px rgba(20,33,61,.035);
                ">
                    <div style="display:flex;align-items:center;gap:12px;">
                        <div style="
                            background:#eaf1ff;
                            color:#2563eb;
                            font-weight:800;
                            padding:9px 11px;
                            border-radius:9px;
                        ">{number}</div>
                        <div>
                            <div style="font-weight:750;color:#14213d;">
                                {name}
                            </div>
                            <div style="font-size:12px;color:#64748b;">
                                {description}
                            </div>
                        </div>
                    </div>
                </div>
            """, unsafe_allow_html=True)

        st.markdown("### ⚙️ System Infrastructure")

        infrastructure = [
            ("Database", "SQLite", "Connected"),
            ("Vector Store", "ChromaDB", "Available"),
            ("Embedding Model", "all-MiniLM-L6-v2", "Configured"),
            ("Interface", "Streamlit", "Running")
        ]

        for component, technology, status in infrastructure:

            st.markdown(f"""
                <div style="
                    display:flex;
                    justify-content:space-between;
                    align-items:center;
                    padding:10px 2px;
                    border-bottom:1px solid #e5eaf2;
                ">
                    <div>
                        <div style="font-size:13px;font-weight:700;
                                    color:#14213d;">
                            {component}
                        </div>
                        <div style="font-size:12px;color:#64748b;">
                            {technology}
                        </div>
                    </div>
                    <div style="font-size:12px;font-weight:700;color:#15803d;">
                        ● {status}
                    </div>
                </div>
            """, unsafe_allow_html=True)

    # Platform Capabilities
    st.write("")
    st.divider()

    st.markdown("### 🚀 Platform Capabilities")

    feature1, feature2, feature3 = st.columns(3)

    with feature1:
        st.markdown("""
            <div class="metric-card">
                <div style="font-size:25px;">🔍</div>
                <h4 style="color:#14213d;">Intelligent Diagnosis</h4>
                <p style="color:#64748b;font-size:13px;">
                    Analyze errors and identify potential causes.
                </p>
            </div>
        """, unsafe_allow_html=True)

    with feature2:
        st.markdown("""
            <div class="metric-card">
                <div style="font-size:25px;">📚</div>
                <h4 style="color:#14213d;">Historical Search</h4>
                <p style="color:#64748b;font-size:13px;">
                    Find similar issues from historical bug records.
                </p>
            </div>
        """, unsafe_allow_html=True)

    with feature3:
        st.markdown("""
            <div class="metric-card">
                <div style="font-size:25px;">🛠️</div>
                <h4 style="color:#14213d;">Fix Recommendations</h4>
                <p style="color:#64748b;font-size:13px;">
                    Get possible solutions with supporting evidence.
                </p>
            </div>
        """, unsafe_allow_html=True)


elif page == "Submit Bug":

    st.markdown(
        '<div class="section-title">Submit a New Bug</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Provide an error message, source code or error log. "
        "The platform will analyze the submission using its agents "
        "and search for similar historical bugs."
    )

    st.write("")

    with st.container(border=True):

        st.markdown("### 📝 Bug Report Details")

        with st.form("bug_submission_form"):

            error = st.text_area(
                "Error Message",
                placeholder=(
                    "Example: IndexError: list index out of range"
                ),
                height=120
            )

            code = st.text_area(
                "Source Code",
                placeholder=(
                    "Paste your problematic source code here..."
                ),
                height=220
            )

            uploaded_file = st.file_uploader(
                "Upload Error Log or Bug Report",
                type=["txt", "log", "py", "json"]
            )

            submitted = st.form_submit_button(
                "🔍 Submit and Analyze Bug",
                type="primary",
                use_container_width=True
            )

    if submitted:

        if error.strip() or code.strip() or uploaded_file:

            file_name = ""
            file_content = ""

            if uploaded_file:

                file_name = uploaded_file.name

                file_content = uploaded_file.getvalue().decode(
                    "utf-8",
                    errors="replace"
                )

            # Save bug report in SQLite
            bug_id, submitted_at = save_bug(
                error,
                code,
                file_name,
                file_content
            )

            query_parts = [
                error.strip(),
                code.strip(),
                file_content.strip()
            ]

            query = "\n".join(
                part for part in query_parts if part
            )

            st.session_state.last_bug = {
                "bug_id": bug_id,
                "submitted_at": submitted_at,
                "query": query
            }

            with st.spinner(
                "🤖 Running agents and searching historical bugs..."
            ):

                
                # Historical bug search
                try:
                    similar_bugs = search_similar_bugs(query)
                    search_error = None

                except Exception as e:
                    similar_bugs = []
                    search_error = str(e)

                # Run multi-agent analysis
                try:
                    orchestrator = load_orchestrator()

                    agent_analysis = orchestrator.analyze_bug(
                        error_message=error,
                        source_code=code,
                        file_content=file_content,
                        log_text=file_content or error,
                        historical_bugs=similar_bugs
                    )

                except Exception as e:
                    agent_analysis = {
                        "status": "failed",
                        "triage_analysis": {
                            "status": "failed",
                            "error": str(e)
                        },
                        "log_analysis": {
                            "status": "failed",
                            "error": str(e)
                        },
                        "source_code": code
                    }
                                    # Persist agent analysis results in SQLite
                try:
                    triage = agent_analysis.get(
                        "triage_analysis", {}
                    )

                    log = agent_analysis.get(
                        "log_analysis", {}
                    )

                    root_cause = agent_analysis.get(
                        "root_cause_analysis", {}
                    )

                    duplicate = agent_analysis.get(
                        "duplicate_analysis", {}
                    )

                    remediation = agent_analysis.get(
                        "remediation_analysis", {}
                    )

                    conn = get_connection()

                    conn.execute("""
                        UPDATE bug_reports
                        SET
                            severity = ?,
                            priority = ?,
                            affected_component = ?,
                            exception_type = ?,
                            root_cause = ?,
                            duplicate_status = ?,
                            recommendations = ?,
                            analysis_status = ?
                        WHERE bug_id = ?
                    """, (
                        triage.get("severity", "Unknown"),
                        triage.get("priority", "Unknown"),
                        triage.get("affected_component", "Unknown"),
                        log.get("exception_type", "Unknown"),
                        root_cause.get(
                            "root_cause_hypothesis",
                            "Insufficient Evidence"
                        ),
                        duplicate.get(
                            "duplicate_status",
                            "Not evaluated"
                        ),
                        json.dumps(
                            remediation.get("recommendations", []),
                            ensure_ascii=False
                        ),
                        agent_analysis.get("status", "failed"),
                        bug_id
                    ))

                    conn.commit()
                    conn.close()

                except Exception as e:
                    st.warning(
                        f"Could not save agent analysis: {e}"
                    )


                
                # Store complete diagnosis results
                st.session_state.diagnosis_results = {
                    "bug_id": bug_id,
                    "agent_analysis": agent_analysis,
                    "similar_bugs": similar_bugs,
                    "search_error": search_error
                }

                # Store individual agent results for dashboard display
                st.session_state.last_triage = agent_analysis.get(
                    "triage_analysis", {}
                )

                st.session_state.last_log_analysis = agent_analysis.get(
                    "log_analysis", {}
                )

                st.session_state.last_root_cause = agent_analysis.get(
                    "root_cause_analysis", {}
                )

                st.session_state.last_duplicate_analysis = agent_analysis.get(
                    "duplicate_analysis", {}
                )

                st.session_state.last_remediation = agent_analysis.get(
                    "remediation_analysis", {}
                )

                st.session_state.last_similar_bugs = similar_bugs


            st.success("Bug report saved successfully!")

            st.markdown(
                f"**Bug ID:** `{bug_id}`"
            )

            st.caption(
                f"Submitted at: {submitted_at}"
            )

            if agent_analysis.get("status") == "completed":

                st.success(
                    "Both agents completed their analysis."
                )

            elif agent_analysis.get("status") == "partial":

                st.warning(
                    "The analysis completed partially."
                )

            else:

                st.warning(
                    "Agent analysis could not be completed."
                )

            st.info(
                "Open the Bug Diagnosis page to view the results "
                "and similar historical bugs."
            )

        else:

            st.warning(
                "Please enter an error message, paste source code, "
                "or upload a file."
            )

# ============================================================
# BUG DIAGNOSIS PAGE
# ============================================================

elif page == "Bug Diagnosis":

    st.title("Bug Diagnosis Center")
    st.caption("View detailed analysis and historical solutions for your submitted bug.")

    
    if st.session_state.last_bug and st.session_state.diagnosis_results:
        bug = st.session_state.last_bug
        results = st.session_state.diagnosis_results

        agent_analysis = results.get("agent_analysis", {})

        triage = agent_analysis.get("triage_analysis", {})
        log_analysis = agent_analysis.get("log_analysis", {})
        root_cause = agent_analysis.get("root_cause_analysis", {})
        duplicate = agent_analysis.get("duplicate_analysis", {})
        remediation = agent_analysis.get("remediation_analysis", {})

        similar_bugs = results.get("similar_bugs", [])


        
        st.subheader("Submitted Error")

        st.info(
            bug.get("query", "No error details available.")
            if isinstance(bug, dict)
            else str(bug)
        )


        st.divider()

        # Triage Agent
        st.subheader("Triage Agent")

        if triage:

            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric(
                    "Severity",
                    triage.get("severity", "Unknown")
                )

            with col2:
                st.metric(
                    "Priority",
                    triage.get("priority", "Unknown")
                )

            with col3:
                st.metric(
                    "Component",
                    triage.get("affected_component", "Unknown")
                )

            with col4:
                confidence = triage.get("confidence", 0)
                st.metric(
                    "Confidence",
                    f"{confidence * 100:.1f}%"
                )

            with st.expander("View Triage Reasoning"):
                st.write(
                    triage.get(
                        "reasoning",
                        "No reasoning available."
                    )
                )

        else:
            st.warning("Triage analysis is not available.")

        st.divider()

        # Log Analysis Agent
        st.subheader("Log Analysis Agent")

        if log_analysis:

            col1, col2 = st.columns(2)

            with col1:
                st.write("**Exception Type**")
                st.write(
                    log_analysis.get(
                        "exception_type",
                        "Not identified"
                    )
                )

                st.write("**Failure Point**")
                
                failure_point = log_analysis.get("failure_point")

                if failure_point:
                    if isinstance(failure_point, dict):
                        st.write(", ".join(
                            f"{key}: {value}"
                            for key, value in failure_point.items()
                        ))
                    else:
                        st.write(failure_point)
                else:
                    st.write("Not identified")


            with col2:
                
                st.write("**Code Path**")

                code_path = log_analysis.get("code_path")

                if code_path:
                    if isinstance(code_path, list):
                        st.write(" → ".join(str(item) for item in code_path))
                    else:
                        st.write(code_path)
                else:
                    st.write("Not identified")


                st.write("**Confidence**")
                confidence = log_analysis.get("confidence", 0)
                st.write(f"{confidence * 100:.1f}%")

        else:
            st.warning("Log analysis is not available.")

        st.divider()

        # Root Cause Agent
        st.divider()
        st.subheader("Root Cause Analysis")

        if root_cause.get("status") == "completed":
            st.write(
                "**Probable Root Cause:**",
                root_cause.get("root_cause_hypothesis", "Not identified")
            )

            st.metric(
                "Confidence",
                f"{root_cause.get('confidence', 0) * 100:.1f}%"
            )

            st.write("**Reasoning:**")
            for reason in root_cause.get("reasoning", []):
                st.write(f"- {reason}")

            st.write("**Supporting Historical Evidence:**")
            for evidence in root_cause.get("supporting_evidence", []):
                st.write(
                    f"- **{evidence.get('bug_id', 'Unknown')}**: "
                    f"{evidence.get('root_cause', 'No details available')} "
                    f"(Similarity: {evidence.get('similarity', 0)}%)"
                )
        else:
            st.info(
                "Insufficient historical evidence to identify a probable root cause."
            )


        # Historical Bug Matches
        st.subheader("Similar Historical Bugs")

        if similar_bugs:

            st.caption(
                "The following records were retrieved from the historical knowledge base."
            )

            for index, result in enumerate(similar_bugs, start=1):

                with st.expander(
                    
                    f"Match {index}: {result.get('title') or result.get('bug_id', 'Historical Bug')}"

                ):

                    st.write(
                        "**Bug ID:**",
                        result.get("bug_id", "Unknown")
                    )

                    st.write(
                        "**Similarity:**",
                        f"{result.get('similarity', 0):.1f}%"
                    )

                    st.write("**Root Cause**")
                    st.write(
                        result.get(
                            "root_cause",
                            "Not available"
                        )
                    )

                    st.write("**Resolution**")
                    st.write(
                        result.get(
                            "resolution",
                            "Not available"
                        )
                    )

        else:
            st.warning(
                "No similar historical bugs were found for this submission."
            )
    
        # Duplicate Detection Agent
        st.divider()
        st.subheader("Duplicate Detection")

        duplicate_status = duplicate.get(
            "duplicate_status",
            duplicate.get("status", "Unknown")
        )

        st.write("**Overall Classification:**", duplicate_status)

        matching_bugs = duplicate.get("matching_bugs", [])

        if matching_bugs:
            for index, match in enumerate(matching_bugs, start=1):
                with st.expander(
                    f"Match {index}: {match.get('bug_id', 'Unknown')}"
                ):
                    st.write(
                        "**Classification:**",
                        match.get("status", "Related")
                    )
                    st.write(
                        "**Similarity:**",
                        f"{match.get('similarity', 0):.1f}%"
                    )
                    st.write(
                        "**Root Cause:**",
                        match.get("root_cause", "Not available")
                    )
                    st.write(
                        "**Resolution:**",
                        match.get("resolution", "Not available")
                    )
        else:
            st.info("No duplicate or related historical bugs were identified.")

        # Remediation Agent
        st.divider()
        st.subheader("Recommended Fixes")

        if remediation.get("status") == "completed":

            recommendations = remediation.get("recommendations", [])

            if recommendations:
                for index, recommendation in enumerate(
                    recommendations, start=1
                ):
                    with st.expander(f"Recommendation {index}", expanded=True):

                        st.write(
                            "**Suggested Fix:**",
                            recommendation.get(
                                "recommendation",
                                recommendation.get("resolution", "Not available")
                            )
                        )

                        st.write(
                            "**Source:**",
                            recommendation.get("source", "Not specified")
                        )

                        st.write(
                            "**Supporting Bug ID:**",
                            recommendation.get("supporting_bug_id", "Not available")
                        )

                        st.write(
                            "**Confidence:**",
                            f"{recommendation.get('confidence', 0) * 100:.1f}%"
                        )

                        st.caption(
                            recommendation.get("reason", "")
                        )
            else:
                st.info("No recommendations are available.")

        else:
            st.warning("Remediation analysis is not available.")


    else:
        st.info(
            "No bug has been analyzed yet. Go to Submit Bug to start a diagnosis."
        )


# ============================================================
# KNOWLEDGE BASE PAGE
# ============================================================

elif page == "Knowledge Base":

    st.title("Historical Knowledge Base")
    st.caption(
        "Explore historical bug reports and their recorded resolutions."
    )

    st.divider()

    st.subheader("Add Resolved Bug to Knowledge Base")

    st.caption(
        "Add a bug only after its resolution has been tested and verified."
    )

    with st.form("add_resolved_bug_form"):

        new_bug_id = st.text_input("Bug ID")

        new_title = st.text_input("Bug Title")

        new_description = st.text_area(
            "Problem Description"
        )

        new_root_cause = st.text_area(
            "Confirmed Root Cause"
        )

        new_resolution = st.text_area(
            "Verified Resolution"
        )

        col1, col2 = st.columns(2)

        with col1:
            new_component = st.selectbox(
                "Component",
                [
                    "Backend",
                    "Frontend",
                    "Database",
                    "API",
                    "Authentication",
                    "Other"
                ]
            )

        with col2:
            new_severity = st.selectbox(
                "Severity",
                ["Critical", "High", "Medium", "Low"]
            )

        confirmed_fix = st.checkbox(
            "I confirm that this fix has been tested and verified."
        )

        submit_bug = st.form_submit_button(
            "Add to Knowledge Base"
        )

        if submit_bug:

            success, message = add_resolved_bug_to_kb(
                new_bug_id,
                new_title,
                new_description,
                new_root_cause,
                new_resolution,
                new_component,
                new_severity,
                confirmed_fix
            )

            if success:
                st.success(message)
                st.rerun()
            else:
                st.error(message)

    try:

        collection = load_collection()

        total_bugs = collection.count()

        st.metric(
            "Total Historical Bug Records",
            total_bugs
        )

        if total_bugs > 0:

            data = collection.get(
                include=["documents", "metadatas"]
            )

            records = []

            for metadata in data["metadatas"]:

                metadata = metadata or {}

                records.append({
                    "Bug ID": metadata.get("bug_id", ""),
                    "Title": metadata.get("title", ""),
                    "Root Cause": metadata.get("root_cause", ""),
                    "Resolution": metadata.get("resolution", ""),
                    "Severity": metadata.get("severity", ""),
                    "Component": metadata.get("component", "")
                })

            df = pd.DataFrame(records)

            search_text = st.text_input(
                "Search historical bugs",
                placeholder="Search by title, bug ID, or root cause..."
            )

            if search_text:

                mask = df.astype(str).apply(
                    lambda column: column.str.contains(
                        search_text,
                        case=False,
                        na=False
                    )
                ).any(axis=1)

                df = df[mask]

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                f"Displaying {len(df)} matching records."
            )

        else:
            st.warning(
                "The historical knowledge base is currently empty."
            )

    except Exception as e:

        st.error(
            f"Unable to load the knowledge base: {e}"
        )


# ============================================================
# BUG HISTORY PAGE
# ============================================================

elif page == "Bug History":

    st.title("Bug History")
    st.caption(
        "Review previously submitted bug reports."
    )

    search_history = st.text_input(
        "Search bug history",
        placeholder="Enter Bug ID or error message..."
    )

    try:

        conn = sqlite3.connect(DB_PATH)

        query = """
            SELECT *
            FROM bug_reports
            ORDER BY submitted_at DESC
        """

        history_df = pd.read_sql_query(
            query,
            conn
        )

        conn.close()

        if search_history:

            mask = history_df.astype(str).apply(
                lambda column: column.str.contains(
                    search_history,
                    case=False,
                    na=False
                )
            ).any(axis=1)

            history_df = history_df[mask]

        st.metric(
            "Total Bug Reports",
            len(history_df)
        )

        if not history_df.empty:

            st.dataframe(
                history_df[
                    [
                        "bug_id",
                        "error_message",
                        "file_name",
                        "submitted_at"
                    ]
                ],
                use_container_width=True,
                hide_index=True
            )

            st.divider()

            st.subheader("Bug Report Details")

            for _, row in history_df.iterrows():

                bug_id = row.get("bug_id", "Unknown")

                with st.expander(
                    f"{bug_id} — {str(row.get('error_message', ''))[:80]}"
                ):

                    st.write("**Submitted At**")
                    st.write(row.get("submitted_at", ""))

                    st.write("**File Name**")
                    st.write(row.get("file_name", "Not provided"))

                    st.write("**Error Message**")
                    st.code(
                        str(row.get("error_message", "")),
                        language="text"
                    )

                    if row.get("source_code"):

                        st.write("**Source Code**")
                        st.code(
                            str(row.get("source_code", "")),
                            language="python"
                        )

                    if row.get("file_content"):

                        st.write("**Uploaded File Content**")
                        st.code(
                            str(row.get("file_content", "")),
                            language="text"
                        )

        else:

            st.info(
                "No matching bug reports found."
            )

    except Exception as e:

        st.error(
            f"Unable to load bug history: {e}"
        )


# ============================================================
# MILESTONE 4 - INDIVIDUAL AGENT PAGES
# ============================================================


elif page == "Triage Agent":

    st.title("🎯 Triage Agent")
    st.caption(
        "Severity classification, priority assessment "
        "and affected component identification."
    )

    triage = st.session_state.get("last_triage", {})

    if triage and triage.get("severity"):

        st.markdown("### Triage Results")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Severity",
                triage.get("severity", "Unknown")
            )

        with col2:
            st.metric(
                "Priority",
                triage.get("priority", "Unknown")
            )

        with col3:
            st.metric(
                "Affected Component",
                triage.get("affected_component", "Unknown")
            )

        with col4:
            confidence = triage.get("confidence", 0)
            st.metric(
                "Confidence",
                f"{confidence * 100:.1f}%"
            )

        st.divider()

        st.markdown("### 🧠 Agent Reasoning")

        st.info(
            triage.get(
                "reasoning",
                "No reasoning available."
            )
        )

    else:
        st.warning(
            "No triage results available. "
            "Please submit a bug first."
        )

        



elif page == "Log Analysis Agent":

    st.title("📜 Log Analysis Agent")
    st.caption("Inspect exception types, failure points and execution paths.")

    log_data = st.session_state.get("last_log_analysis", {})
    if log_data:
        st.subheader("Latest Log Analysis")
        for label, key in [
            ("Status", "status"),
            ("Exception Type", "exception_type"),
            ("Failure Point", "failure_point"),
            ("Code Path", "code_path"),
            ("Confidence", "confidence"),
        ]:
            value = log_data.get(key, "Not identified")
            if key == "confidence" and isinstance(value, (int, float)):
                value = f"{value * 100:.1f}%"
            st.write(f"**{label}:**")
            st.write(value)
        with st.expander("View complete log analysis data"):
            st.json(log_data)
    else:
        st.info("No log analysis is available yet. Submit a bug first.")


elif page == "Root Cause Agent":

    st.title("🔎 Root Cause Agent")
    st.caption("Review the probable cause and the evidence supporting it.")

    root_data = st.session_state.get("last_root_cause", {})
    if root_data:
        st.subheader("Root Cause Findings")
        hypothesis = root_data.get(
            "root_cause_hypothesis",
            root_data.get("root_cause", "Not identified")
        )
        st.write("**Probable Root Cause**")
        st.info(hypothesis)

        confidence = root_data.get("confidence")
        if isinstance(confidence, (int, float)):
            st.metric("Confidence", f"{confidence * 100:.1f}%")

        reasoning = root_data.get("reasoning", [])
        if reasoning:
            st.write("**Reasoning**")
            if isinstance(reasoning, list):
                for item in reasoning:
                    st.write(f"- {item}")
            else:
                st.write(reasoning)

        evidence = root_data.get("supporting_evidence", [])
        if evidence:
            st.write("**Supporting Historical Evidence**")
            st.json(evidence)

        with st.expander("View complete root cause data"):
            st.json(root_data)
    else:
        st.info("No root cause results are available yet. Submit a bug first.")


elif page == "Duplicate Detection Agent":

    st.title("🧩 Duplicate Detection Agent")
    st.caption("Compare the submitted issue with similar historical bug reports.")

    duplicate_data = st.session_state.get("last_duplicate_analysis", {})
    if duplicate_data:
        duplicate_status = duplicate_data.get(
            "duplicate_status",
            duplicate_data.get("status", "Unknown")
        )
        st.metric("Duplicate Classification", str(duplicate_status))

        matches = duplicate_data.get("matching_bugs", [])
        if matches:
            st.subheader("Potential Matches")
            for index, match in enumerate(matches, start=1):
                with st.expander(
                    f"Match {index}: {match.get('bug_id', 'Unknown')}"
                ):
                    st.write("**Classification:**", match.get("status", "Related"))
                    similarity = match.get("similarity")
                    if isinstance(similarity, (int, float)):
                        st.write("**Similarity:**", f"{similarity:.1f}%")
                    st.write("**Root Cause:**", match.get("root_cause", "Not available"))
                    st.write("**Resolution:**", match.get("resolution", "Not available"))
        else:
            st.info("The agent did not return any matching bug records.")

        with st.expander("View complete duplicate analysis data"):
            st.json(duplicate_data)
    else:
        st.info("No duplicate detection results are available yet. Submit a bug first.")


elif page == "Remediation Agent":

    st.title("🛠️ Remediation Agent")
    st.caption("Review possible fixes and the historical evidence behind them.")

    remediation_data = st.session_state.get("last_remediation", {})
    if remediation_data:
        recommendations = remediation_data.get("recommendations", [])
        if recommendations:
            for index, recommendation in enumerate(recommendations, start=1):
                with st.expander(f"Recommendation {index}", expanded=True):
                    suggested_fix = recommendation.get(
                        "recommendation",
                        recommendation.get("resolution", "No fix details provided")
                    )
                    st.write("**Suggested Fix**")
                    st.write(suggested_fix)
                    st.write("**Source:**", recommendation.get("source", "Not specified"))
                    st.write(
                        "**Supporting Bug ID:**",
                        recommendation.get("supporting_bug_id", "Not available")
                    )
                    confidence = recommendation.get("confidence")
                    if isinstance(confidence, (int, float)):
                        st.write("**Confidence:**", f"{confidence * 100:.1f}%")
                    reason = recommendation.get("reason")
                    if reason:
                        st.caption(reason)
        else:
            st.info("The agent did not return any recommendations.")

        st.warning(
            "Recommendations are suggestions for developer review. "
            "The platform does not automatically modify source code."
        )
        with st.expander("View complete remediation data"):
            st.json(remediation_data)
    else:
        st.info("No remediation results are available yet. Submit a bug first.")



elif page == "Defect Pattern Analytics":

    st.title("📊 Defect Pattern Analytics")
    st.caption(
        "Analyze submitted bugs using saved multi-agent diagnosis results."
    )

    conn = get_connection()

    records = conn.execute("""
        SELECT
            bug_id,
            error_message,
            source_code,
            file_name,
            file_content,
            submitted_at,
            severity,
            priority,
            affected_component,
            exception_type,
            root_cause,
            duplicate_status,
            recommendations,
            analysis_status
        FROM bug_reports
        ORDER BY submitted_at DESC
    """).fetchall()

    conn.close()

    columns = [
        "bug_id", "error_message", "source_code",
        "file_name", "file_content", "submitted_at",
        "severity", "priority", "affected_component",
        "exception_type", "root_cause", "duplicate_status",
        "recommendations", "analysis_status"
    ]

    if not records:
        st.info("Submit bug reports to begin building analytics.")

    else:
        analytics_df = pd.DataFrame(records, columns=columns)

        search_filter = st.text_input(
            "Filter submitted reports",
            placeholder="Search error text, file name or Bug ID..."
        )

        if search_filter:
            searchable = analytics_df[
                ["bug_id", "error_message", "file_name", "file_content"]
            ].fillna("").astype(str)

            mask = searchable.apply(
                lambda col: col.str.contains(
                    search_filter,
                    case=False,
                    regex=False
                )
            ).any(axis=1)

            analytics_df = analytics_df[mask]

        if analytics_df.empty:
            st.warning("No reports match your search.")
        else:
            total_reports = len(analytics_df)

            analyzed_df = analytics_df[
                analytics_df["analysis_status"].isin(
                    ["completed", "partial"]
                )
            ]

            metric1, metric2, metric3 = st.columns(3)

            metric1.metric("Reports in View", total_reports)

            metric2.metric(
                "Analyzed Reports",
                len(analyzed_df)
            )

            metric3.metric(
                "Distinct Uploaded Files",
                analytics_df["file_name"].replace(
                    "", pd.NA
                ).nunique()
            )

            st.divider()

            # Severity distribution
            st.subheader("1. Bug Severity Distribution")

            severity_data = (
                analyzed_df["severity"]
                .replace(["", "Unknown"], pd.NA)
                .dropna()
            )

            if not severity_data.empty:
                st.bar_chart(severity_data.value_counts())
            else:
                st.info("No saved severity results available.")

            # Priority distribution
            st.subheader("2. Bug Priority Distribution")

            priority_data = (
                analyzed_df["priority"]
                .replace(["", "Unknown"], pd.NA)
                .dropna()
            )

            if not priority_data.empty:
                st.bar_chart(priority_data.value_counts())
            else:
                st.info("No saved priority results available.")

            # Component distribution
            st.subheader("3. Affected Components")

            component_data = (
                analyzed_df["affected_component"]
                .replace(["", "Unknown"], pd.NA)
                .dropna()
            )

            if not component_data.empty:
                st.bar_chart(component_data.value_counts())
            else:
                st.info("No saved component results available.")

            # Exception distribution
            st.subheader("4. Common Exception Types")

            exception_data = (
                analyzed_df["exception_type"]
                .replace(["", "Unknown"], pd.NA)
                .dropna()
            )

            if not exception_data.empty:
                st.bar_chart(exception_data.value_counts())
            else:
                st.info("No saved exception results available.")

            # Duplicate analysis
            st.subheader("5. Duplicate Detection Patterns")

            duplicate_data = (
                analyzed_df["duplicate_status"]
                .replace(["", "Not evaluated"], pd.NA)
                .dropna()
            )

            if not duplicate_data.empty:
                st.bar_chart(duplicate_data.value_counts())
            else:
                st.info("No duplicate detection results available.")

            # Root cause patterns
            st.subheader("6. Root Cause Patterns")

            root_data = (
                analyzed_df["root_cause"]
                .replace(
                    ["", "Unknown", "Insufficient Evidence"],
                    pd.NA
                )
                .dropna()
            )

            if not root_data.empty:
                root_counts = root_data.value_counts().head(10)
                st.bar_chart(root_counts)
            else:
                st.info("No sufficient root-cause findings available.")

            # Submission trend
            st.subheader("7. Submission Trend")

            analytics_df["submitted_at"] = pd.to_datetime(
                analytics_df["submitted_at"],
                errors="coerce"
            )

            trend = (
                analytics_df.dropna(subset=["submitted_at"])
                .assign(
                    date=lambda frame:
                    frame["submitted_at"].dt.date.astype(str)
                )
                .groupby("date")
                .size()
                .rename("Bug Reports")
            )

            if not trend.empty:
                st.line_chart(trend)
            else:
                st.info("No valid submission timestamps available.")

            # Detailed reports
            st.subheader("8. Submitted Bug Reports")

            st.dataframe(
                analytics_df[
                    [
                        "bug_id",
                        "error_message",
                        "severity",
                        "priority",
                        "affected_component",
                        "exception_type",
                        "duplicate_status",
                        "analysis_status",
                        "submitted_at"
                    ]
                ],
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                "Analytics are based on saved agent outputs. "
                "Older reports without persisted analysis are excluded "
                "from agent-based charts. Root-cause hypotheses and "
                "recommendations are not confirmed fixes."
            )



elif page == "System Testing":

    st.title("🧪 System Testing")
    st.caption("Discover available tests and run the project's pytest suite.")

    tests_directory = "tests"
    if os.path.isdir(tests_directory):
        test_files = sorted(
            name for name in os.listdir(tests_directory)
            if name.startswith("test_") and name.endswith(".py")
        )
        if test_files:
            st.write("**Discovered test files**")
            for test_file in test_files:
                st.write(f"- `{tests_directory}/{test_file}`")
        else:
            st.info("No files matching test_*.py were found in the tests folder.")
    else:
        st.warning("The tests folder was not found in the current application directory.")

    st.code("python -m pytest tests/ -v", language="bash")

    if st.button("Run Test Suite", type="primary"):
        with st.spinner("Running pytest. This may take a little while..."):
            try:
                result = subprocess.run(
                    [sys.executable, "-m", "pytest", "tests/", "-v"],
                    capture_output=True,
                    text=True,
                    timeout=180,
                    check=False
                )
                if result.returncode == 0:
                    st.success("Test suite completed successfully.")
                else:
                    st.warning(
                        f"Test command finished with exit code {result.returncode}."
                    )
                if result.stdout:
                    st.text_area(
                        "Test Output",
                        result.stdout,
                        height=320
                    )
                if result.stderr:
                    with st.expander("Test Errors / Diagnostics"):
                        st.code(result.stderr)
            except subprocess.TimeoutExpired:
                st.error("The test suite exceeded the 180-second time limit.")
            except Exception as exc:
                st.error(f"Unable to run the test suite: {exc}")


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "Intelligent Bug Diagnosis Platform | "
    "AI-Assisted Software Debugging | Development Preview"
)
