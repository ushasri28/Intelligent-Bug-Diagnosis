
import pandas as pd
from sentence_transformers import SentenceTransformer
import chromadb
import os

# Project paths
DATASET_PATH = "datasets/combined_historical_bugs.csv"
DB_PATH = "knowledge_base/chroma_db"

# Load combined dataset
print("Loading combined historical bug dataset...")

df = pd.read_csv(DATASET_PATH)

# Check required columns
required_columns = [
    "bug_id", "title", "description",
    "root_cause", "resolution"
]

if not all(column in df.columns for column in required_columns):
    raise ValueError("Dataset is missing required columns.")

# Fill missing values instead of deleting useful records
df = df.fillna("")

# Remove records without a title or description
df = df[
    (df["title"].astype(str).str.strip() != "") |
    (df["description"].astype(str).str.strip() != "")
]

# Remove duplicate bug IDs
df = df.drop_duplicates(subset=["bug_id"])

# Prepare searchable documents
documents = []
metadatas = []

for _, row in df.iterrows():

    text = (
        f"Bug: {row['title']}. "
        f"Description: {row['description']}. "
        f"Root cause: {row['root_cause']}. "
        f"Resolution: {row['resolution']}. "
        f"Product: {row.get('product', '')}. "
        f"Component: {row.get('component', '')}. "
        f"Severity: {row.get('severity', '')}."
    )

    documents.append(text)

    metadatas.append({
        "bug_id": str(row["bug_id"]),
        "title": str(row["title"])[:500],
        "root_cause": str(row["root_cause"])[:1000],
        "resolution": str(row["resolution"])[:1000],
        "source": str(row.get("source", "Unknown")),
        "source_url": str(row.get("source_url", ""))[:1000]
    })

# Load local embedding model
print("Loading embedding model...")

model = SentenceTransformer("all-MiniLM-L6-v2")

# Generate embeddings
print("Generating embeddings...")

embeddings = model.encode(
    documents,
    show_progress_bar=True
).tolist()

# Create persistent ChromaDB database
print("Updating vector database...")

client = chromadb.PersistentClient(path=DB_PATH)

# Recreate collection to remove outdated records
try:
    client.delete_collection(name="historical_bugs")
except Exception:
    pass

collection = client.create_collection(
    name="historical_bugs"
)

# Insert records in batches
batch_size = 100

for start in range(0, len(documents), batch_size):

    end = start + batch_size

    collection.add(
        ids=df["bug_id"].astype(str).tolist()[start:end],
        documents=documents[start:end],
        embeddings=embeddings[start:end],
        metadatas=metadatas[start:end]
    )

print("\nKnowledge base created successfully!")
print("Total bugs indexed:", collection.count())

print("\nRecords by source:")

print(
    df["source"].value_counts()
    if "source" in df.columns
    else "Source information unavailable"
)
