"""Pre-download ChromaDB models to avoid delays during first PDF upload"""

import chromadb
from chromadb.config import Settings

print("=" * 60)
print("Downloading ChromaDB Embedding Models")
print("=" * 60)
print("\nThis is a one-time setup to download the embedding model.")
print("Size: ~79MB")
print("\nDownloading...")

# Initialize ChromaDB client (this triggers model download)
client = chromadb.PersistentClient(
    path="./chroma_research_db",
    settings=Settings(anonymized_telemetry=False)
)

# Create a temporary collection to ensure model is downloaded
try:
    collection = client.get_or_create_collection(name="setup_test")

    # Add a dummy document to trigger embedding generation
    collection.add(
        documents=["This is a test document to download the embedding model."],
        ids=["test_id"],
        metadatas=[{"type": "setup"}]
    )

    print("\n" + "=" * 60)
    print("SUCCESS! Model downloaded successfully")
    print("=" * 60)
    print("\nThe embedding model is now cached.")
    print("PDF uploads will be much faster now!")

    # Clean up
    client.delete_collection("setup_test")

except Exception as e:
    print(f"\nError: {str(e)}")
    print("You may need to run this script again.")