import os
import chromadb
from pypdf import PdfReader

def read_pdf(path):
    reader = PdfReader(path)
    return "".join((p.extract_text() or "") for p in reader.pages)

def make_chunks(text, size=800, overlap=150):
    chunks = []
    start = 0
    while start < len(text):
        chunks.append(text[start:start + size])
        start += size - overlap
    return chunks

client = chromadb.PersistentClient(path="db")
collection = client.get_or_create_collection("career")

if collection.count() == 0:
    ids, docs, metas = [], [], []
    for f in os.listdir("data"):
        if f.endswith(".pdf"):
            text = read_pdf(os.path.join("data", f))
            for i, c in enumerate(make_chunks(text)):
                ids.append(f"{f}-{i}")
                docs.append(c)
                metas.append({"source": f})
    collection.add(ids=ids, documents=docs, metadatas=metas)
    print("Database ban gaya:", collection.count(), "chunks")
else:
    print("Database pehle se bana hua hai:", collection.count(), "chunks")

results = collection.query(
    query_texts=["What skills does a data scientist need?"],
    n_results=3,
)
for doc, meta in zip(results["documents"][0], results["metadatas"][0]):
    print("\n[", meta["source"], "]")
    print(doc[:300])