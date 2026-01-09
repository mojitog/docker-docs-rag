from fastapi import FastAPI
from pydantic import BaseModel
import ollama
import re
from src.retrieve import retrive_hits  # your existing function

from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path

app = FastAPI(title="Docker Docs RAG Assistant")

STATIC_DIR = Path(__file__).parent / "static"

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

@app.get("/")
def home():
    return FileResponse(STATIC_DIR / "index.html")

chat_model = "hf.co/bartowski/Llama-3.2-1B-Instruct-GGUF"

MIN_SCORE = 0.60
MIN_OVERLAP = 2

DOCKER_KEYWORDS = {
    "docker", "dockerfile", "compose", "container", "containers",
    "image", "images", "build", "run", "volume", "volumes",
    "network", "registry", "daemon", "docker desktop", "swarm"
}

STOPWORDS = {
    "the","a","an","and","or","to","of","in","on","for","with","is","are",
    "how","what","why","can","i","do","does","it","this","that","you","your"
}

class ChatIn(BaseModel):
    question: str

class ChatOut(BaseModel):
    answer: str
    sources: list[dict]
    top_score: float
    overlap: int

def looks_like_docker_question(q: str) -> bool:
    ql = q.lower()
    return any(k in ql for k in DOCKER_KEYWORDS)

def keywords(text: str) -> set[str]:
    toks = re.findall(r"[a-zA-Z0-9_]+", text.lower())
    return {t for t in toks if len(t) >= 3 and t not in STOPWORDS}

def overlap_count(question: str, hits) -> int:
    qk = keywords(question)
    ctx = " ".join((h.payload or {}).get("text","") for h in hits)
    ck = keywords(ctx)
    return len(qk & ck)

def format_sources(hits):
    sources = []
    for h in hits:
        p = h.payload or {}
        sources.append({
            "score": float(h.score),
            "path": p.get("path", "unknown"),
            "chunk_id": p.get("chunk_id", "unknown"),
            "preview": (p.get("text", "")[:200] + "...").replace("\n", " "),
        })
    return sources

def build_context(hits, max_chars=4000):
    parts, total = [], 0
    for h in hits:
        p = h.payload or {}
        path = p.get("path", "unknown")
        text = p.get("text", "").strip()
        block = f"[SOURCE: {path}]\n{text}"
        if total + len(block) > max_chars:
            break
        parts.append(block)
        total += len(block)
    return "\n\n---\n\n".join(parts)

def build_system_prompt(context: str) -> str:
    return f"""You are a Docker documentation assistant.

Rules (follow strictly):
- Use ONLY the information in CONTEXT. Do not use outside knowledge.
- If the answer is not clearly found in CONTEXT, say: "I don't know based on the provided documentation."
- Always cite sources using: (SOURCE: <path>)
- Keep answers concise and technical.

CONTEXT:
{context}
"""

@app.get("/health")
def health():
    return {"ok": True}

@app.post("/chat", response_model=ChatOut)
def chat(body: ChatIn):
    q = body.question.strip()
    if not q:
        return ChatOut(answer="Ask a question.", sources=[], top_score=0.0, overlap=0)

    if not looks_like_docker_question(q):
        return ChatOut(
            answer="I can only answer questions about Docker documentation.",
            sources=[],
            top_score=0.0,
            overlap=0,
        )

    hits = retrive_hits(q)
    if not hits:
        return ChatOut(answer="I don't know based on the provided documentation.", sources=[], top_score=0.0, overlap=0)

    top_score = float(hits[0].score)
    ov = overlap_count(q, hits)

    filtered = [h for h in hits if float(h.score) >= MIN_SCORE]
    if (top_score < MIN_SCORE) or (ov < MIN_OVERLAP) or (not filtered):
        return ChatOut(answer="I don't know based on the provided documentation.", sources=[], top_score=top_score, overlap=ov)

    context = build_context(filtered)
    system = build_system_prompt(context)

    resp = ollama.chat(
        model=chat_model,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": q},
        ],
        stream=False,
    )
    answer = resp["message"]["content"].strip()

    return ChatOut(
        answer=answer,
        sources=format_sources(filtered),
        top_score=top_score,
        overlap=ov,
    )
