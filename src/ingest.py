import json
from pathlib import Path
from tqdm import tqdm

dataset_dir = Path("data/docker-docs")
output_file = Path("data/raw/docs.jsonl")

def read_data(path: Path):
    return path.read_text(encoding="utf-8", errors="ignore")


def main():
    if not dataset_dir.exists():
        raise SystemExit(
            f"Dataset directory {dataset_dir} does not exist. Please download the dataset first."
        )
    output_file.parent.mkdir(parents=True, exist_ok=True)

    md_files = list(dataset_dir.rglob("*.md")) + list(dataset_dir.rglob("*.mdx")) + list(dataset_dir.rglob("*.txt"))

    md_files = [f for f in md_files if f.is_file()]
    #md_files = md_files[:300]  # Limit to first 300 files for testing

    count_written = 0
    with output_file.open("w", encoding="utf-8") as out_f:
        for path in tqdm(md_files, desc="Ingestion files"):
            try:
                content = read_data(path).strip()
                doc = {
                    "doc_id": str(path.relative_to(dataset_dir)).replace("\\", "/"),
                    "source": "github",
                    "repo": "docker/docs",
                    "path": str(path.relative_to(dataset_dir)).replace("\\", "/"),
                    "text": content,
                }
                out_f.write(json.dumps(doc, ensure_ascii=False) + "\n")
                count_written += 1
            except Exception as e:
                print(f"Error processing file {path}: {e}")

            print(f"Written {count_written} documents to {output_file}")

if __name__ == "__main__": 
    main()
