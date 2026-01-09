import json
import uuid
from pathlib import Path
from tqdm import tqdm
import ollama

from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance, PointStruct

chunk_file = Path("data/processed/chunks.jsonl")

qdrant_url = "http://localhost:6333"
collection_name = "docker_docs_chunks"

embed_model = "hf.co/CompendiumLabs/bge-base-en-v1.5-gguf"

batch_size = 4

def iter_jsonl(path: Path):
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                yield json.loads(line)

def embed_texts(texts):
    try:
        response = ollama.embed(model=embed_model, input=texts)
        return response["embeddings"]
    except Exception as e:
        print(f"Batching embedding failed: {e} trying individual embeddings.")

def ensure_collection(client: QdrantClient, vector_size: int):
    existing = [c.name for c in client.get_collections().collections]
    if collection_name not in existing:
        client.create_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
        )

def main():
    if not chunk_file.exists():
        raise SystemExit(
            f"Chunk file {chunk_file} does not exist. Please run the chunking step first."
        )

    client = QdrantClient(url=qdrant_url)

    chunks = list(iter_jsonl(chunk_file))
    if not chunks:
        raise SystemExit("No chunks found to ingest.")
    
    total = 0
    for i in tqdm(range(0, len(chunks), batch_size), desc="Indexing into qdrant"):
        batch = chunks[i : i + batch_size]
        texts = [chunk["text"] for chunk in batch]
        embeddings = embed_texts(texts)
        
        if i == 0:
            ensure_collection(client, vector_size=len(embeddings[0]))
        
        points = []
        for chunk, embedding in zip(batch, embeddings):
            points.append(
                PointStruct(
                    id = str(uuid.uuid4()),
                    vector=embedding,
                    payload={
                        "chunk_id": chunk["chunk_id"],
                        "doc_id": chunk["doc_id"],
                        "repo": chunk.get("repo", "unknown"),
                        "path": chunk.get("path", "unknown"),
                        "text": chunk["text"],
                    },
                )
            )
        client.upsert(collection_name=collection_name, points=points)
        total += len(points)

        print(f"Indexed {total} chunks into collection '{collection_name}'.")

if __name__ == "__main__":
    main()