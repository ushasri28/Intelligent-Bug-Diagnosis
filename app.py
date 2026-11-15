
import streamlit as st
import sqlite3
import os
import uuid
from datetime import datetime
import chromadb
from sentence_transformers import SentenceTransformer

# Application configuration
st.set_page_config(
    page_title="Intelligent Bug Diagnosis Platform",
    page_icon="🐞",
    layout="wide"
)

# Database paths
os.makedirs("database", exist_ok=True)

SQLITE_PATH = "database/bug_history.db"
CHROMA_PATH = "knowledge_base/chroma_db"


# Load embedding model only once
@st.cache_resource
def load_model():
    return SentenceTransformer("all-MiniLM-L6-v2")


# Connect to ChromaDB
@st.cache_resource
def load_collection():
    client = chromadb.PersistentClient(path=CHROMA_PATH)
    return client.get_collection(name="historical_bugs")


# Database initialization
def initialize_database():
    conn = sqlite3.connect(SQLITE_PATH)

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


# Save a bug report
def save_bug(error, code, file_name, file_content):
    bug_id = str(uuid.uuid4())[:8]
    submitted_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = sqlite3.connect(SQLITE_PATH)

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


# Search for similar historical bugs
def search_similar_bugs(query):
    model = load_model()
    collection = load_collection()

    if collection.count() == 0:
        return []

    embedding = model.encode([query]).tolist()

    results = collection.query(
        query_embeddings=embedding,
        n_results=min(3, collection.count()),
        include=["documents", "metadatas", "distances"]
    )

    similar_bugs = []

    for i in range(len(results["ids"][0])):
        similar_bugs.append({
            "bug_id": results["ids"][0][i],
            "details": results["documents"][0][i],
            "root_cause": results["metadatas"][0][i]["root_cause"],
            "resolution": results["metadatas"][0][i]["resolution"],
            "distance": results["distances"][0][i]
        })

    return similar_bugs


# Initialize database
initialize_database()


# Application interface
st.title("🐞 Intelligent Bug Diagnosis Platform")

st.write(
    "An AI-assisted platform for identifying software bugs "
    "and recommending possible solutions."
)

st.divider()

st.subheader("Bug Submission")

error = st.text_area(
    "Enter Error Message",
    placeholder="Example: IndexError: list index out of range"
)

code = st.text_area(
    "Paste Your Source Code",
    placeholder="Paste your problematic code here..."
)

uploaded_file = st.file_uploader(
    "Upload Error Log or Bug Report",
    type=["txt", "log", "py", "json"]
)


# Submit report
if st.button("Submit Bug", type="primary"):

    if error.strip() or code.strip() or uploaded_file:

        file_name = ""
        file_content = ""

        if uploaded_file:
            file_name = uploaded_file.name
            file_content = uploaded_file.getvalue().decode(
                "utf-8", errors="replace"
            )

        bug_id, submitted_at = save_bug(
            error,
            code,
            file_name,
            file_content
        )

        st.success("Bug report submitted successfully!")

        st.write("**Bug ID:**", bug_id)
        st.write("**Submitted At:**", submitted_at)

        # Build search query from submitted information
        query_parts = [
            error.strip(),
            code.strip(),
            file_content.strip()
        ]

        query = "\n".join(part for part in query_parts if part)

        # Find similar historical bugs
        st.divider()
        st.subheader("Similar Historical Bugs")

        try:
            with st.spinner("Searching historical bug records..."):
                similar_bugs = search_similar_bugs(query)

            if similar_bugs:
                st.success("Similar bugs found!")

                for bug in similar_bugs:
                    with st.expander(
                        f"{bug['bug_id']} - Distance: {bug['distance']:.4f}"
                    ):
                        st.write("**Bug Details:**", bug["details"])
                        st.write("**Root Cause:**", bug["root_cause"])
                        st.write("**Suggested Resolution:**", bug["resolution"])

            else:
                st.info("No historical bug records are available.")

        except Exception as e:
            st.error("Unable to search the historical knowledge base.")
            st.caption(str(e))

    else:
        st.warning(
            "Please enter an error message, paste source code, "
            "or upload a file."
        )


# Display previous submissions
st.divider()
st.subheader("Previous Bug Submissions")

conn = sqlite3.connect(SQLITE_PATH)

records = conn.execute("""
    SELECT bug_id, error_message, file_name, submitted_at
    FROM bug_reports
    ORDER BY submitted_at DESC
""").fetchall()

conn.close()

if records:
    for record in records:
        with st.expander("Bug ID: " + record[0]):
            st.write("**Error:**", record[1] or "Not provided")
            st.write("**File:**", record[2] or "No file uploaded")
            st.write("**Submitted:**", record[3])
else:
    st.info("No bug reports have been submitted yet.")
