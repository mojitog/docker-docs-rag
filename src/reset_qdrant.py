from qdrant_client import QdrantClient

QDRANT_URL = "http://localhost:6333"
COLLECTION = "docker_docs_chunks"

def main():
    client = QdrantClient(url=QDRANT_URL)

    existing = [c.name for c in client.get_collections().collections]
    if COLLECTION in existing:
        client.delete_collection(collection_name=COLLECTION)
        print(f"Deleted collection: {COLLECTION}")
    else:
        print(f"Collection not found: {COLLECTION}")

if __name__ == "__main__":
    main()