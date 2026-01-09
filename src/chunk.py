import json
from pathlib import Path
from tqdm import tqdm
from langchain_text_splitters import RecursiveCharacterTextSplitter

input_file = Path("data/raw/docs.jsonl")
output_file = Path("data/processed/chunks.jsonl")

def iter_jsonl(path: Path):
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                yield json.loads(line)

def main():
    if not input_file.exists():
        raise SystemExit(
            f"Input file {input_file} does not exist. Please run the ingestion step first."
        )
    output_file.parent.mkdir(parents=True, exist_ok=True)

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=120,
        separators=["\n\n", "\n", " ", ""]
    )

    total_docs = 0
    total_chunks = 0

    with output_file.open("w", encoding="utf-8") as out_f:
        for doc in tqdm(iter_jsonl(input_file), desc="chunking documents"):
            total_docs += 1
            try:
                text = doc.get("text", "").strip()
                if not text:
                    continue
                doc_id = doc["doc_id"]
                source_repo = doc.get("repo", "unknown")
                source_path = doc.get("path", "unknown")
                chunks = text_splitter.split_text(text)
                for i, chunk in enumerate(chunks):
                    chunk = chunk.strip()
                    if not chunk:
                        continue
                    chunk_doc = {
                        "chunk_id": f"{doc_id}::chunk_{i:04d}",
                        "doc_id": doc_id,
                        "source": doc.get("source", "unknown"),
                        "repo": source_repo,
                        "path": source_path,
                        "text": chunk,
                    }
                    out_f.write(json.dumps(chunk_doc, ensure_ascii=False) + "\n")
                    total_chunks += 1
            except Exception as e:
                print(f"Error processing document {doc['doc_id']}: {e}")

    print(f"Processed {total_docs} documents into {total_chunks} chunks. Output written to {output_file}")
if __name__ == "__main__":
    main()
