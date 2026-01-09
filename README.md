# Docker Docs RAG Assistant

This project is a **Retrieval-Augmented Generation (RAG)** assistant built on top of the official Docker documentation.

The goal was to **learn how to build a practical RAG system end-to-end**, not just call an LLM API.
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


This project also plays as an important practice for following tech stacks:
User (Web UI / API)
FastAPI
Retrieval Logic
Qdrant (Vector DB)
Chunking (LangChain)
LLM

## Hallucination mitigation (important part)
It uses multiple safeguards:
1. **Domain filter** – only Docker-related questions are allowed
2. **Similarity threshold** – low-confidence retrieval is rejected
3. **Keyword overlap check** – retrieved context must actually match the question
4. **Citation enforcement** – answers must include source

If any of these fail, the system replies:
> *"I don't know based on the provided documentation."*

## Project Structure

rag_docs_assistance/
├── src/
│ ├── api.py # FastAPI backend
│ ├── chat.py # CLI chat version
│ ├── retrive.py # Vector retrieval logic (Qdrant)
│ ├── chunk.py # Document chunking
│ ├── ingest.py # Docs ingestion
│ └── static/
│ └── index.html # Simple web UI
├── data/
│ ├── raw/ # Ingested docs
│ └── processed/ # Chunked docs
├── requirements.txt
└── README.md

## How to run locally

### 1. Start Qdrant
docker run -p 6333:6333 -v qdrant_data:/qdrant/storage qdrant/qdrant

### 2. Install dependencies
First create a python virtual environment (for windows users)
python -m venv venv

And then activate the python environment by:
./venv/Script/activate

Then Install requirements
pip install requirements.txt

### 3. Ingest and index docs
python src/ingest.py
python src/chunk.py
python src/index.py

### 4. Build and start the docker container
docker compose up --build

### 4. The chatbot is ready!
In your browser open http://localhost:8000

### Examples
Below you can see two example of built chatbot.

![Alt text](data/imgs/1.jpg)
![Alt text](data/imgs/2.jpg)

Now you can get all informations about Docker. 

