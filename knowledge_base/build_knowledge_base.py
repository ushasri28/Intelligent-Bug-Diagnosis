
import os
import re

import pandas as pd
import chromadb
from sentence_transformers import SentenceTransformer


# ==================================================
# 1. PROJECT CONFIGURATION
# ==================================================

DATASET_PATH = "datasets/combined_historical_bugs.csv"
DB_PATH = "knowledge_base/chroma_db"
COLLECTION_NAME = "historical_bugs"
MODEL_NAME = "all-MiniLM-L6-v2"


# ==================================================
# 2. EXCEPTION TYPE EXTRACTION
# ==================================================


def extract_exception_type(text):

    if not text:
        return "Unknown"

    exception_pattern = (
        r"\b([A-Za-z_][A-Za-z0-9_]*"
        r"(?:Error|Exception))\b"
    )

    matches = re.findall(
        exception_pattern,
        str(text)
    )

    if not matches:
        return "Unknown"

    # Reject incomplete or suspicious matches
    valid_matches = [
        name for name in matches
        if len(name) > 6
        and name not in {"nError", "nException"}
    ]

    if not valid_matches:
        return "Unknown"

    # Prefer the first valid exception
    return valid_matches[0]



# ==================================================
# 3. LOAD AND VALIDATE DATASET
# ==================================================

print("Loading historical bug dataset...")

df = pd.read_csv(DATASET_PATH)

required_columns = [
    "bug_id",
    "title",
    "description",
    "root_cause",
    "resolution"
]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Dataset is missing columns: {missing_columns}"
    )

df = df.fillna("")

df = df[
    (df["title"].astype(str).str.strip() != "") |
    (df["description"].astype(str).str.strip() != "")
].copy()

df = df.drop_duplicates(subset=["bug_id"])

print("Records available:", len(df))


# ==================================================
# 4. PREPARE SEARCHABLE DOCUMENTS
# ==================================================

documents = []
metadatas = []
ids = []

for _, row in df.iterrows():

    bug_id = str(row["bug_id"]).strip()

    title = str(row["title"]).strip()
    description = str(row["description"]).strip()
    root_cause = str(row["root_cause"]).strip()
    resolution = str(row["resolution"]).strip()

    product = str(row.get("product", "")).strip()
    component = str(row.get("component", "")).strip()
    severity = str(row.get("severity", "")).strip()

    # Extract exception type from available bug information
    exception_text = " ".join([
        title,
        description,
        root_cause
    ])

    exception_type = extract_exception_type(
        exception_text
    )

    # Prioritize title and problem description
    text_parts = [
        f"Bug: {title}",
        f"Problem: {description}",
        f"Exception Type: {exception_type}",
        f"Root Cause: {root_cause}",
        f"Resolution: {resolution}",
        f"Product: {product}",
        f"Component: {component}"
    ]

    document = ". ".join(
        part for part in text_parts
        if part.split(": ", 1)[-1].strip()
    )

    ids.append(bug_id)
    documents.append(document)

    metadatas.append({
        "bug_id": bug_id,
        "title": title[:500],
        "root_cause": root_cause[:1000],
        "resolution": resolution[:1000],
        "exception_type": exception_type,
        "product": product[:200],
        "component": component[:200],
        "severity": severity[:100],
        "source": str(row.get("source", "Unknown"))[:200],
        "source_url": str(row.get("source_url", ""))[:1000]
    })


# ==================================================
# 5. VALIDATE PREPARED DATA
# ==================================================

print("\nPrepared IDs:", len(ids))
print("Prepared documents:", len(documents))
print("Prepared metadata:", len(metadatas))

assert len(ids) == len(documents) == len(metadatas)

if not documents:
    raise ValueError("No valid bug records found.")


# ==================================================
# 6. LOAD EMBEDDING MODEL
# ==================================================

print("\nLoading embedding model...")

model = SentenceTransformer(MODEL_NAME)


# ==================================================
# 7. GENERATE EMBEDDINGS
# ==================================================

print("\nGenerating embeddings...")

embeddings = model.encode(
    documents,
    batch_size=32,
    show_progress_bar=True,
    normalize_embeddings=True
).tolist()

assert len(embeddings) == len(documents)


# ==================================================
# 8. CREATE CHROMADB COLLECTION
# ==================================================

print("\nCreating vector database...")

os.makedirs(DB_PATH, exist_ok=True)

client = chromadb.PersistentClient(
    path=DB_PATH
)

# Remove old collection
try:
    client.delete_collection(
        name=COLLECTION_NAME
    )
    print("Previous collection removed.")
except Exception:
    print("No previous collection found.")

collection = client.create_collection(
    name=COLLECTION_NAME,
    metadata={"hnsw:space": "cosine"}
)


# ==================================================
# 9. INSERT RECORDS IN BATCHES
# ==================================================

batch_size = 100

for start in range(0, len(documents), batch_size):

    end = min(
        start + batch_size,
        len(documents)
    )

    collection.add(
        ids=ids[start:end],
        documents=documents[start:end],
        embeddings=embeddings[start:end],
        metadatas=metadatas[start:end]
    )

    print(
        f"Indexed {end}/{len(documents)} records"
    )


# ==================================================
# 10. VERIFY KNOWLEDGE BASE
# ==================================================

print("\nKnowledge base created successfully!")

print(
    "Total bugs indexed:",
    collection.count()
)

print("\nRecords by source:")

if "source" in df.columns:
    print(df["source"].value_counts())
else:
    print("Source information unavailable")

print("\nException types:")

print(
    pd.Series([
        metadata["exception_type"]
        for metadata in metadatas
    ]).value_counts()
)
