
import pandas as pd
from sentence_transformers import SentenceTransformer
import chromadb

# Project paths
DATASET_PATH = "datasets/combined_historical_bugs.csv"
DB_PATH = "knowledge_base/chroma_db"

print("Loading combined historical bug dataset...")
df = pd.read_csv(DATASET_PATH)

# Check required columns
required_columns = [
    "bug_id", "title", "description",
    "root_cause", "resolution"
]

if not all(column in df.columns for column in required_columns):
    raise ValueError("Dataset is missing required columns.")

# Clean missing values
df = df.fillna("")

# Keep records with a title or description
df = df[
    (df["title"].astype(str).str.strip() != "") |
    (df["description"].astype(str).str.strip() != "")
]

# Remove duplicate bug IDs
df = df.drop_duplicates(subset=["bug_id"])

# Prepare searchable documents
documents = []
metadatas = []
ids = []

for _, row in df.iterrows():

    bug_id = str(row["bug_id"])
    title = str(row["title"]).strip()
    description = str(row["description"]).strip()
    root_cause = str(row["root_cause"]).strip()
    resolution = str(row["resolution"]).strip()
    product = str(row.get("product", "")).strip()
    component = str(row.get("component", "")).strip()
    severity = str(row.get("severity", "")).strip()

    text_parts = [
        f"Bug Title: {title}",
        f"Problem Description: {description}",
        f"Root Cause: {root_cause}",
        f"Solution: {resolution}",
        f"Product: {product}",
        f"Affected Component: {component}",
        f"Severity: {severity}"
    ]

    text = ". ".join(
        part for part in text_parts
        if part.split(": ", 1)[-1].strip()
    )

    ids.append(bug_id)
    documents.append(text)

    metadatas.append({
        "bug_id": bug_id,
        "title": title[:500],
        "root_cause": root_cause[:1000],
        "resolution": resolution[:1000],
        "source": str(row.get("source", "Unknown")),
        "source_url": str(row.get("source_url", ""))[:1000]
    })

# Verify record counts
print("Prepared IDs:", len(ids))
print("Prepared documents:", len(documents))
print("Prepared metadata:", len(metadatas))

assert len(ids) == len(documents) == len(metadatas)

# Load embedding model
print("Loading embedding model...")
model = SentenceTransformer("all-MiniLM-L6-v2")

# Generate embeddings
print("Generating embeddings...")
embeddings = model.encode(
    documents,
    show_progress_bar=True
).tolist()

assert len(embeddings) == len(documents)

# Create persistent ChromaDB database
print("Updating vector database...")
client = chromadb.PersistentClient(path=DB_PATH)

# Recreate collection
try:
    client.delete_collection(name="historical_bugs")
except Exception:
    pass

collection = client.create_collection(
    name="historical_bugs",
    metadata={"hnsw:space": "cosine"}
)

# Insert records in batches
batch_size = 100

for start in range(0, len(documents), batch_size):

    end = min(start + batch_size, len(documents))

    collection.add(
        ids=ids[start:end],
        documents=documents[start:end],
        embeddings=embeddings[start:end],
        metadatas=metadatas[start:end]
    )

print("\nKnowledge base created successfully!")
print("Total bugs indexed:", collection.count())

print("\nRecords by source:")
if "source" in df.columns:
    print(df["source"].value_counts())
else:
    print("Source information unavailable")
