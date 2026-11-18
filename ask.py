import os
import chromadb
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
llm = Groq(api_key=os.getenv("GROQ_API_KEY"))

db = chromadb.PersistentClient(path="db")
collection = db.get_collection("career")

def answer(question):
    results = collection.query(query_texts=[question], n_results=4)
    docs = results["documents"][0]
    metas = results["metadatas"][0]

    context = "\n\n".join(
        f"[Source: {m['source']}]\n{d}" for d, m in zip(docs, metas)
    )

    system_prompt = (
        "You are a career guidance assistant. Answer ONLY using the context given. "
        "If the context does not contain the answer, say you don't have enough "
        "information. Keep the answer clear and short. "
        "Reply in the same language as the question."
    )
    user_prompt = f"Context:\n{context}\n\nQuestion: {question}"

    r = llm.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )
    sources = sorted(set(m["source"] for m in metas))
    return r.choices[0].message.content, sources

while True:
    q = input("\nSawal likhein (band karne ke liye exit): ")
    if q.strip().lower() == "exit":
        break
    text, sources = answer(q)
    print("\nJawab:\n" + text)
    print("\nSources:", ", ".join(sources))