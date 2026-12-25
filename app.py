import os
import chromadb
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
llm = Groq(api_key=os.getenv("GROQ_API_KEY"))


@st.cache_resource
def get_collection():
    db = chromadb.PersistentClient(path="db")
    return db.get_collection("career")


collection = get_collection()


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
    text = r.choices[0].message.content
    sources = sorted(set(m["source"] for m in metas))
    if "don't have enough information" in text.lower():
        sources = []
    return text, sources


st.set_page_config(page_title="Career Guidance Chatbot", page_icon="🎓")   

with st.sidebar:
    st.header("About")
    st.write("A RAG chatbot that answers tech career questions from U.S. BLS Occupational Outlook Handbook PDFs.")
    st.write("**Tech:** Python, Streamlit, ChromaDB, Groq API")
    if st.button("Clear chat"):
        st.session_state.messages = []
        st.rerun()

st.title("🎓 Career Guidance Chatbot")
st.caption("Ask about tech careers. Answers come from U.S. BLS Occupational Outlook Handbook pages.")

if "messages" not in st.session_state:
    st.session_state.messages = []

examples = [
    "Which skills does a data scientist need?",
    "How can I become a web developer?",
    "What does a software developer do?",
]
clicked = None
if not st.session_state.messages:
    st.info("👋 Welcome! Ask me about tech careers, or try an example:")
    cols = st.columns(3)
    for col, ex in zip(cols, examples):
        if col.button(ex, use_container_width=True):
            clicked = ex

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

typed = st.chat_input("Ask a career question (English)")
q = typed or clicked
if q:
    st.session_state.messages.append({"role": "user", "content": q})
    with st.chat_message("user"):
        st.markdown(q)

    with st.chat_message("assistant"):
        with st.spinner("Searching..."):
            text, sources = answer(q)
        st.markdown(text)
        if sources:
            st.caption("Sources: " + ", ".join(sources))

    full = text
    if sources:
        full += f"\n\n*Sources: {', '.join(sources)}*"
    st.session_state.messages.append({"role": "assistant", "content": full})
