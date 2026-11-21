
import streamlit as st
import sqlite3
import os
import uuid
import chromadb
import pandas as pd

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
CHROMA_PATH = "knowledge_base/chroma_db"

os.makedirs("database", exist_ok=True)


# ==================================================
# 2. LIGHT THEME - CUSTOM CSS
# ==================================================

st.markdown("""
<style>

.stApp {
    background-color: #f5f7fb;
    color: #1e293b;
}

[data-testid="stSidebar"] {
    background-color: #ffffff;
    border-right: 1px solid #e2e8f0;
}

[data-testid="stSidebar"] * {
    color: #1e293b;
}

.main-title {
    font-size: 32px;
    font-weight: 800;
    color: #172554;
}

.subtitle {
    color: #64748b;
    font-size: 14px;
}

.metric-card {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    padding: 22px;
    border-radius: 14px;
    min-height: 125px;
    box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
}

.metric-label {
    color: #64748b;
    font-size: 14px;
}

.metric-value {
    color: #1e3a8a;
    font-size: 30px;
    font-weight: 800;
    margin-top: 8px;
}

.section-title {
    font-size: 22px;
    font-weight: 700;
    color: #172554;
    margin-top: 15px;
}

div.stButton > button {
    background-color: #2563eb;
    color: white;
    border: none;
    border-radius: 8px;
    font-weight: 600;
    padding: 9px 20px;
}

div.stButton > button:hover {
    background-color: #1d4ed8;
    color: white;
}

div[data-testid="stExpander"] {
    background-color: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 10px;
}

[data-testid="stMetric"] {
    background-color: #ffffff;
    border: 1px solid #e2e8f0;
    padding: 15px;
    border-radius: 10px;
}

div[data-testid="stDataFrame"] {
    background-color: #ffffff;
    border-radius: 10px;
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

    conn.commit()
    conn.close()


def save_bug(error, code, file_name, file_content):

    bug_id = str(uuid.uuid4())[:8]

    submitted_at = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    conn = get_connection()

    conn.execute("""
        INSERT INTO bug_reports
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






def search_similar_bugs(query):

    import re

    if not query or not query.strip():
        return []

    model = load_model()
    collection = load_collection()

    if collection.count() == 0:
        return []

    # Detect exception type
    exception_match = re.search(
        r"\b([A-Za-z_][A-Za-z0-9_]*(?:Error|Exception))\b",
        query
    )

    query_exception = (
        exception_match.group(1)
        if exception_match
        else "Unknown"
    )

    # Map exception to historical bug category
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

    # Extract actual error message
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

        # Validate historical exception compatibility
        if query_exception != "Unknown":

            if historical_exception != "Unknown":

                if historical_exception.lower() != query_exception.lower():
                    continue

            elif not expected_category:
                # Do not show unclassified records
                # for unsupported exception types.
                continue

        # Category matching
        category_match = False

        if expected_category:
            category_match = (
                expected_category.lower() in document.lower()
            )

        # Reject unrelated records when category is known
        if expected_category and not category_match:
            continue

        # Minimum semantic similarity
        if similarity < 40:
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
            "Bug History"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown("### SYSTEM STATUS")

    st.success("Application Active")

    st.info("SQLite Database Connected")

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

    st.markdown(
        '<div class="section-title">'
        'Dashboard Overview'
        '</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Monitor your bug reports, agent-based analysis, "
        "and historical knowledge base."
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">
                Total Bugs Submitted
            </div>
            <div class="metric-value">
                {total_bugs}
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col2:

        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">
                Historical Bugs Indexed
            </div>
            <div class="metric-value">
                {knowledge_count}
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col3:

        st.markdown("""
        <div class="metric-card">
            <div class="metric-label">
                Multi-Agent Diagnosis
            </div>
            <div class="metric-value">
                Active
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")

    left, right = st.columns([1.4, 1])

    with left:

        st.markdown("### Recent Bug Submissions")

        if records:

            for record in records[:5]:

                with st.container(border=True):

                    st.markdown(
                        f"**Bug ID:** `{record[0]}`"
                    )

                    st.write(
                        record[1] or
                        "No error message provided"
                    )

                    st.caption(record[5])

        else:

            st.info("No bug submissions yet.")

    with right:

        st.markdown("### Platform Modules")

        st.markdown("""
        - 📝 Bug Submission
        - 🧭 Triage Agent
        - 📋 Log Analysis Agent
        - 🔗 Multi-Agent Orchestrator
        - 🔍 Historical Bug Search
        - 🗄️ SQLite Bug History
        - 📊 ChromaDB Knowledge Base
        """)

        st.markdown("### Technology Stack")

        st.caption(
            "Python | Streamlit | SQLite | ChromaDB | "
            "Sentence Transformers | Rule-Based Agents"
        )


# ==================================================
# 9. SUBMIT BUG PAGE
# ==================================================

elif page == "Submit Bug":

    st.markdown(
        '<div class="section-title">'
        'Submit a New Bug'
        '</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Provide the error message, source code, or an error log "
        "to run the Triage Agent, Log Analysis Agent, "
        "and historical bug search."
    )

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
                "Running agents and searching historical bug records..."
            ):

                # Run both agents through the orchestrator
                try:

                    orchestrator = load_orchestrator()

                    agent_analysis = orchestrator.analyze_bug(
                        error_message=error,
                        source_code=code,
                        file_content=file_content,
                        log_text=file_content or error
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

                # Search historical bugs
                try:

                    similar_bugs = search_similar_bugs(query)

                    search_error = None

                except Exception as e:

                    similar_bugs = []

                    search_error = str(e)

                # Store all results
                st.session_state.diagnosis_results = {
                    "bug_id": bug_id,
                    "agent_analysis": agent_analysis,
                    "similar_bugs": similar_bugs,
                    "search_error": search_error
                }

            st.success(
                "Bug report saved successfully."
            )

            st.markdown(
                f"**Bug ID:** `{bug_id}`"
            )

            st.markdown(
                f"**Submitted At:** {submitted_at}"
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
                "Open the Bug Diagnosis page to view the agent results "
                "and similar historical bugs."
            )

        else:

            st.warning(
                "Please enter an error message, paste source code, "
                "or upload a file."
            )


# ==================================================
# 10. BUG DIAGNOSIS PAGE
# ==================================================

elif page == "Bug Diagnosis":

    st.markdown(
        '<div class="section-title">'
        'Bug Diagnosis Center'
        '</div>',
        unsafe_allow_html=True
    )

    results = st.session_state.diagnosis_results

    if results:

        st.markdown(
            f"**Analyzed Bug ID:** `{results['bug_id']}`"
        )

        agent_analysis = results.get(
            "agent_analysis", {}
        )

        triage = agent_analysis.get(
            "triage_analysis", {}
        )

        log_analysis = agent_analysis.get(
            "log_analysis", {}
        )

        st.markdown("## Multi-Agent Analysis")

        status = agent_analysis.get(
            "status", "unknown"
        )

        if status == "completed":

            st.success("Orchestrator Status: Completed")

        elif status == "partial":

            st.warning("Orchestrator Status: Partial")

        else:

            st.error("Orchestrator Status: Failed")

        # ------------------------------------------
        # TRIAGE AGENT RESULTS
        # ------------------------------------------

        st.markdown("### 🧭 Triage Agent")

        if triage.get("status") == "failed" or "error" in triage:

            st.error(
                "Triage Agent failed: "
                + str(triage.get("error", "Unknown error"))
            )

        elif triage:

            c1, c2, c3 = st.columns(3)

            with c1:

                st.metric(
                    "Severity",
                    triage.get("severity", "Unknown")
                )

            with c2:

                st.metric(
                    "Priority",
                    triage.get("priority", "Unknown")
                )

            with c3:

                st.metric(
                    "Affected Component",
                    triage.get("affected_component", "Unknown")
                )

            confidence = triage.get("confidence", 0)

            st.write(
                f"**Confidence score:** {confidence:.2f}"
            )

            st.progress(
                max(0.0, min(1.0, float(confidence)))
            )

            st.write(
                "**Reasoning:**",
                triage.get("reasoning", "Not available")
            )

        else:

            st.info("No triage result is available.")

        st.divider()

        # ------------------------------------------
        # LOG ANALYSIS AGENT RESULTS
        # ------------------------------------------

        st.markdown("### 📋 Log Analysis Agent")

        if (
            log_analysis.get("status") == "failed"
            or "error" in log_analysis
        ):

            st.error(
                "Log Analysis Agent failed: "
                + str(log_analysis.get("error", "Unknown error"))
            )

        elif log_analysis:

            st.write(
                "**Exception Type:**",
                log_analysis.get("exception_type", "Unknown")
            )

            st.write(
                "**Error Message:**",
                log_analysis.get("error_message", "Not available")
            )

            failure_point = log_analysis.get(
                "failure_point", {}
            )

            st.markdown("**Failure Point**")

            if failure_point:

                st.write(
                    f"File: `{failure_point.get('file', 'Unknown')}`"
                )

                st.write(
                    f"Line: `{failure_point.get('line', 'Unknown')}`"
                )

                st.write(
                    f"Method: `{failure_point.get('method', 'Unknown')}`"
                )

            else:

                st.info(
                    "Failure point could not be extracted."
                )

            st.markdown("**Probable Code Path**")

            code_path = log_analysis.get(
                "code_path", []
            )

            if code_path:

                for entry in code_path:
                    st.code(entry)

            else:

                st.write("No stack-trace entries found.")

            log_confidence = log_analysis.get(
                "confidence", 0
            )

            st.write(
                f"**Confidence score:** {log_confidence:.2f}"
            )

            st.progress(
                max(0.0, min(1.0, float(log_confidence)))
            )

        else:

            st.info(
                "No log analysis result is available."
            )

        st.divider()

        # ------------------------------------------
        # SIMILAR HISTORICAL BUGS
        # ------------------------------------------

        st.markdown("## Similar Historical Bugs")

        if results.get("search_error"):

            st.error(
                "Historical knowledge base search failed."
            )

            st.caption(results["search_error"])

        similar_bugs = results.get(
            "similar_bugs", []
        )

        if similar_bugs:

            st.success(
                f"Found {len(similar_bugs)} similar historical bug records."
            )

            for index, bug in enumerate(
                similar_bugs, start=1
            ):

                with st.expander(
                    f"Match {index} | Bug ID: {bug['bug_id']} | "
                    f"Similarity: {bug['similarity']:.1f}%",
                    expanded=(index == 1)
                ):

                    st.markdown("**Bug Details**")

                    st.write(bug["details"])

                    st.markdown("**Possible Root Cause**")

                    st.write(bug["root_cause"])

                    st.markdown("**Suggested Resolution**")

                    st.write(bug["resolution"])

                    st.progress(
                        bug["similarity"] / 100
                    )

                    st.caption(
                        f"Vector distance: {bug['distance']:.4f}"
                    )

        else:

            st.info(
                "No similar historical bugs were found."
            )

    else:

        st.info(
            "No diagnosis is available yet. Submit a bug first."
        )


# ==================================================
# 11. KNOWLEDGE BASE PAGE
# ==================================================

elif page == "Knowledge Base":

    st.markdown(
        '<div class="section-title">'
        'Historical Knowledge Base'
        '</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Explore historical bug records indexed in ChromaDB."
    )

    try:

        collection = load_collection()

        total = collection.count()

        st.metric(
            "Total Historical Bug Records",
            total
        )


        if total > 0:

            # Retrieve all historical bug records
            data = collection.get(
                limit=total,
                include=[
                    "documents",
                    "metadatas"
                ]
            )

            rows = []

            for i, bug_id in enumerate(data["ids"]):

                metadata = data["metadatas"][i] or {}

                rows.append({
                    "Bug ID": bug_id,

                    "Title": metadata.get(
                        "title", "Not available"
                    ),

                    "Root Cause": metadata.get(
                        "root_cause", "Not available"
                    ),

                    "Resolution": metadata.get(
                        "resolution", "Not available"
                    )
                })

            df = pd.DataFrame(rows)

            search_text = st.text_input(
                "Search historical bug records"
            )

            if search_text:

                mask = df.astype(str).apply(
                    lambda column: column.str.contains(
                        search_text,
                        case=False,
                        na=False,
                        regex=False
                    )
                ).any(axis=1)

                df = df[mask]

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                f"Showing {len(df)} matching records "
                f"out of {total} historical records."
            )

        else:

            st.warning(
                "The historical knowledge base is empty."
            )


    except Exception as e:

        st.error(
            "Unable to connect to the historical knowledge base."
        )

        st.caption(str(e))


# ==================================================
# 12. BUG HISTORY PAGE
# ==================================================

elif page == "Bug History":

    st.markdown(
        '<div class="section-title">'
        'Bug Submission History'
        '</div>',
        unsafe_allow_html=True
    )

    records = get_bug_history()

    if records:

        st.metric(
            "Total Submitted Reports",
            len(records)
        )

        search_id = st.text_input(
            "Search by Bug ID or Error Message"
        )

        for record in records:

            bug_id = record[0]

            error_message = (
                record[1] or "No error message"
            )

            source_code = record[2] or ""

            file_name = (
                record[3] or "No file uploaded"
            )

            file_content = record[4] or ""

            submitted_at = record[5]

            if search_id:

                if (
                    search_id.lower() not in bug_id.lower()
                    and search_id.lower() not in error_message.lower()
                ):
                    continue

            with st.expander(
                f"Bug ID: {bug_id} | {submitted_at}"
            ):

                st.markdown("**Error Message**")

                st.write(error_message)

                st.markdown("**Uploaded File**")

                st.write(file_name)

                if source_code:

                    st.markdown("**Source Code**")

                    st.code(source_code)

                if file_content:

                    st.markdown("**File Content**")

                    st.code(file_content)

    else:

        st.info(
            "No bug reports have been submitted yet."
        )


# ==================================================
# 13. FOOTER
# ==================================================

st.divider()

st.caption(
    "Intelligent Bug Diagnosis Platform | "
    "AI-Assisted Software Debugging | Development Preview"
)
