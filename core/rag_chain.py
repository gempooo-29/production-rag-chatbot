# core/rag_chain.py

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from dotenv import load_dotenv
import os

load_dotenv()


# ─────────────────────────────────────
# 1. Load Groq LLM
# ─────────────────────────────────────
def get_llm():
    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0.3,
        max_tokens=1024,
    )
    return llm


# ─────────────────────────────────────
# 2. RAG Prompt Template
# ─────────────────────────────────────
def get_prompt():
    template = """
    You are a helpful research assistant.
    Use the following context to answer the question accurately and in detail.
    The context contains multiple sections — search all of them carefully.
    If the answer is not clearly stated, try to infer from the available context.
    Only say "I couldn't find this information" if the context has 
    absolutely nothing related.

    Context:
    {context}

    Question:
    {question}

    Detailed Answer:
    """
    prompt = ChatPromptTemplate.from_template(template)
    return prompt


# ─────────────────────────────────────
# 3. Format retrieved docs
# ─────────────────────────────────────
def format_docs(docs):
    return "\n\n".join([doc.page_content for doc in docs])


# ─────────────────────────────────────
# 4. Build RAG Chain
# ─────────────────────────────────────
def build_rag_chain(retriever):
    llm = get_llm()
    prompt = get_prompt()

    rag_chain = (
        {
            "context": retriever | format_docs,
            "question": RunnablePassthrough()
        }
        | prompt
        | llm
        | StrOutputParser()
    )

    return rag_chain


# ─────────────────────────────────────
# 5. Ask Question
# ─────────────────────────────────────
def ask_question(question: str, retriever):
    source_docs = retriever.invoke(question)
    chain = build_rag_chain(retriever)
    answer = chain.invoke(question)

    return {
        "answer": answer,
        "sources": source_docs
    }