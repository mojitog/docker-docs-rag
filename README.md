# Docker Docs RAG Assistant

This project is a **Retrieval-Augmented Generation (RAG)** assistant built on top of the official Docker documentation.

The goal was to **learn how to build a practical end-to-end RAG system**, not just call an LLM API.
It focuses on:
- correct retrieval
- reducing hallucinations
- explainable answers with sources
- simple but realistic deployment architecture

The assistant only answers questions **when it can find evidence in the documentation**.  
If not, it explicitly refuses.

---

## What this project does

- Ingests public Docker documentation (Markdown files)
- Chunks and embeds the documents
- Stores embeddings in a vector database (Qdrant)
- Retrieves relevant chunks for a user query
- Generates an answer **only using retrieved context**
- Shows the source documents used for the answer
- Refuses unrelated or unsupported questions


This project also plays as an important practice for following tech stacks and frameworks:
- FastAPI
- LLM (Ollama)
- Vector Database (Qdrant)
- LangChain 
- Regex

## Hallucination mitigation (important part)
It uses multiple safeguards:
1. **Domain filter** – only Docker-related questions are allowed
2. **Similarity threshold** – low-confidence retrieval is rejected
3. **Keyword overlap check** – retrieved context must actually match the question
4. **Citation enforcement** – answers must include source

If any of these fail, the system replies:
> *"I don't know based on the provided documentation."*

## Project Structure

```text
rag_docker_docs/
├── src/
│   ├── api.py           # FastAPI backend
│   ├── chat.py          # CLI chat version
│   ├── retrive.py       # Vector retrieval logic (Qdrant)
│   ├── chunk.py         # Document chunking
│   ├── ingest.py        # Document ingestion
│   ├── index.py         # Document embedding
│   ├── reser_qdrant.py  
│   └── static/
│       └── index.html   # Simple web UI
├── data/
│   ├── raw/             # Ingested documents
│   └── processed/       # Chunked documents
│   └── imgs/            # README images
├── docker-compose.yml   # Multi-container configuration and orchestration
├── Dockerfile           # Docker image build instructions
├── requirements.txt     # Project dependencies
└── README.md            # Project documentation

```

## How to run locally

## Installation and Setup

### 1. Start Qdrant

Run the Qdrant vector database using Docker with persistent storage.

```bash
docker run -p 6333:6333 -v qdrant_data:/qdrant/storage qdrant/qdrant
```

Qdrant will be available at `http://localhost:6333`.

### 2. Install Dependencies

Open a new terminal and create a Python virtual environment:

```bash
python -m venv venv
```

Activate the virtual environment (Windows PowerShell):

```powershell
.\venv\Scripts\Activate.ps1
```

Install the required Python packages:

```bash
pip install -r requirements.txt
```

## 2. How to run using docker
docker compose up --build

### The chatbot is ready!
In your browser open http://localhost:8000

### Examples
Below you can see two examples of (relevant and irrelevant) asked from the chatbot.

#### Relevant Question 
![Alt text](data/imgs/1.jpg)

#### Irrelevant Question
![Alt text](data/imgs/2.jpg)

Now you can get all informations about Docker. 