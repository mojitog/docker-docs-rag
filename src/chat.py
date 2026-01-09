import ollama
from retrieve import retrive_hits
import re

chat_model = "hf.co/bartowski/Llama-3.2-1B-Instruct-GGUF"

min_score = 0.60
min_overlap = 2 

def format_sources(hits):
    """Return a human-friendly sources list."""
    sources = []
    for h in hits:
        p = h.payload or {}
        sources.append(
            {
                "score": float(h.score),
                "path": p.get("path", "unknown"),
                "chunk_id": p.get("chunk_id", "unknown"),
                "text_preview": (p.get("text", "")[:180] + "...").replace("\n", " "),
            }
        )
    return sources

def build_context(hits, max_chars: int = 4000) -> str:
    """
    Build the context passed to the LLM.
    We include SOURCE tags so the model can cite them.
    """
    parts = []
    total = 0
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
- If the answer is not clearly found in CONTEXT, say: "I don't know based on the provided documentation.", and do not write even 1 more word than that.
- Always cite sources using: (SOURCE: <path>)
- Keep answers concise and technical.

CONTEXT:
{context}
"""
DOCKER_KEYWORDS = {
    "docker", "dockerfile", "compose", "container", "containers",
    "image", "images", "build", "run", "volume", "volumes",
    "network", "registry", "daemon", "docker desktop", "swarm"
}

def looks_like_docker_question(q: str) -> bool:
    ql = q.lower()
    return any(k in ql for k in DOCKER_KEYWORDS)

STOPWORDS = {
    "the","a","an","and","or","to","of","in","on","for","with","is","are",
    "how","what","why","can","i","do","does","it","this","that","you","your"
}

def keywords(text: str) -> set[str]:
    toks = re.findall(r"[a-zA-Z0-9_]+", text.lower())
    return {t for t in toks if len(t) >= 3 and t not in STOPWORDS}

def overlap_ok(question: str, hits) -> tuple[bool, int]:
    qk = keywords(question)
    # Use only top 3 chunks to compute overlap (less noise)
    ctx = " ".join((h.payload or {}).get("text","") for h in hits)
    ck = keywords(ctx)
    overlap = len(qk & ck)
    return (overlap >= min_overlap, overlap)

def main():
    print("RAG Docker Docs Assistant")
    print("Type 'exit' to quit.\n")
    while True:
        user_question = input("Ask any question about Docker: ").strip()
        print("\n")
        if not user_question:
            continue
        if user_question.lower() in {"exit", "quit"}:
            break

        if not looks_like_docker_question(user_question):
            print("Your question does not seem to be about Docker. Please ask a Docker-related question.\n")
            continue

        hits = retrive_hits(user_question)
        val_hits = []
        for hit in hits:
            relative, overlap = overlap_ok(user_question, hits)
            if relative:
                val_hits.append(hit)
        if not val_hits:
            print("No relevant sources found based on keyword overlap.")
            print("There is no relevant answer based on the context.")
            continue
        filtered_hits = [h for h in val_hits if h.score >= min_score]

        if not filtered_hits:
            print("No relevant sources found with sufficient score.")
            print("There is no relevant answer based on the context.")
            return

        context = build_context(filtered_hits)
        system_prompt = build_system_prompt(context)

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_question},
        ]

        response = ollama.chat(model=chat_model, messages=messages, stream=True)
        for chunk in response:
            print(chunk['message']['content'], end='', flush=True)
        print("\n")

        print("\nSources:")
        for src in format_sources(filtered_hits):
            print(f"- Score: {src['score']:.4f}, Path: {src['path']}, Preview: {src['text_preview']}")

if __name__ == "__main__":
    main()
