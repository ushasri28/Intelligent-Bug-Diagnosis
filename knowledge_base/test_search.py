
from sentence_transformers import SentenceTransformer
import chromadb

DB_PATH = "knowledge_base/chroma_db"

print("Loading embedding model...")
model = SentenceTransformer("all-MiniLM-L6-v2")

client = chromadb.PersistentClient(path=DB_PATH)

collection = client.get_collection(
    name="historical_bugs"
)

print("\nTotal indexed records:", collection.count())

queries = [
    "IndexError: list index out of range",
    "Application crashes when dividing a number by zero",
    "Null pointer exception while accessing an object"
]

for query in queries:

    print("\n" + "=" * 60)
    print("SEARCH QUERY:", query)
    print("=" * 60)

    embedding = model.encode(query).tolist()

    results = collection.query(
        query_embeddings=[embedding],
        n_results=5
    )

    for i in range(len(results["ids"][0])):

        metadata = results["metadatas"][0][i]

        print("\nBug ID:", metadata["bug_id"])
        print("Title:", metadata["title"])
        print("Source:", metadata["source"])
        print("Distance:", results["distances"][0][i])
        print("-" * 40)
