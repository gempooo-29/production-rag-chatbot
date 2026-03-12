# core/embedder.py

import os
from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

load_dotenv()


# ─────────────────────────────────────
# 1. Get Embeddings Model
# ─────────────────────────────────────
def get_embeddings():
    embeddings = HuggingFaceEmbeddings(
        model_name="all-MiniLM-L6-v2",
        model_kwargs={"device": "cpu"}
    )
    return embeddings


# ─────────────────────────────────────
# 2. Create Vector Store
# ─────────────────────────────────────
def create_vectorstore(chunks):
    embeddings = get_embeddings()
    vectorstore = FAISS.from_documents(
        documents=chunks,
        embedding=embeddings
    )
    print(f"✅ Vector store created with {len(chunks)} chunks")
    return vectorstore


# ─────────────────────────────────────
# 3. Get Retriever (MMR)
# ─────────────────────────────────────
def get_retriever(vectorstore, k=8):
    retriever = vectorstore.as_retriever(
        search_type="mmr",
        search_kwargs={
            "k": k,
            "fetch_k": 20
        }
    )
    return retriever


# ─────────────────────────────────────
# 4. Save & Load FAISS
# ─────────────────────────────────────
def save_vectorstore(vectorstore, path="vectorstore/index"):
    os.makedirs("vectorstore", exist_ok=True)
    vectorstore.save_local(path)
    print(f"✅ Vector store saved to {path}")


def load_vectorstore(path="vectorstore/index"):
    embeddings = get_embeddings()
    vectorstore = FAISS.load_local(
        path,
        embeddings,
        allow_dangerous_deserialization=True
    )
    print(f"✅ Vector store loaded from {path}")
    return vectorstore