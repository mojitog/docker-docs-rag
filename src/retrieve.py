import ollama
from qdrant_client import QdrantClient
import os

qdrant_url = os.getenv("qdrant_url", "http://qdrant:6333")
collection = os.getenv("collection", "docker_docs_chunks")
embed_model = os.getenv("embed_model", "hf.co/CompendiumLabs/bge-base-en-v1.5-gguf")

def embed_texts(texts):
    return ollama.embed(model=embed_model, input=texts)["embeddings"]

def retrive_hits(q):
    client = QdrantClient(url=qdrant_url)

    qv = embed_texts(q)[0]

    hits = client.query_points(
        collection_name=collection,
        query=qv,
        limit=5,
        with_payload=True,
    ).points

    return hits

def main():
    q = input("Ask any question about Docker: ").strip()
    hits= retrive_hits()
    print("\nTop 5 relevant chunks:")
    for h in hits:
        payload = h.payload or {}
        text = (payload.get("text") or "").replace("\n", " ")
        print(f"- Score: {h.score:.4f}, Text: {text[:200]}...")


if __name__ == "__main__":
    main()