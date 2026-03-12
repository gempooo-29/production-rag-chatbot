# core/loader.py

import os
import asyncio
import tempfile
os.environ["USER_AGENT"] = "production-rag-chatbot/1.0"

from langchain_community.document_loaders import (
    PyPDFLoader,
    Docx2txtLoader,
    WebBaseLoader,
    TextLoader
)
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_transformers import BeautifulSoupTransformer


# ─────────────────────────────────────
# Helper — read file content
# ─────────────────────────────────────
def read_file_content(uploaded_file):
    import inspect
    content = uploaded_file.read()
    if inspect.iscoroutine(content):
        import nest_asyncio
        nest_asyncio.apply()
        loop = asyncio.get_event_loop()
        content = loop.run_until_complete(content)
    return content


# ─────────────────────────────────────
# 1. Load PDF
# ─────────────────────────────────────
def load_pdf(uploaded_file):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(read_file_content(uploaded_file))
        tmp_path = tmp.name
    try:
        loader = PyPDFLoader(tmp_path)
        documents = loader.load()
    finally:
        os.unlink(tmp_path)
    return documents


# ─────────────────────────────────────
# 2. Load DOCX
# ─────────────────────────────────────
def load_docx(uploaded_file):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".docx") as tmp:
        tmp.write(read_file_content(uploaded_file))
        tmp_path = tmp.name
    try:
        loader = Docx2txtLoader(tmp_path)
        documents = loader.load()
    finally:
        os.unlink(tmp_path)
    return documents


# ─────────────────────────────────────
# 3. Load TXT
# ─────────────────────────────────────
def load_txt(uploaded_file):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".txt") as tmp:
        tmp.write(read_file_content(uploaded_file))
        tmp_path = tmp.name
    try:
        loader = TextLoader(tmp_path, encoding="utf-8")
        documents = loader.load()
    finally:
        os.unlink(tmp_path)
    return documents


# ─────────────────────────────────────
# 4. Load Website
# ─────────────────────────────────────
def load_website(url: str):
    from langchain_community.document_loaders import AsyncChromiumLoader
    from langchain_community.document_transformers import BeautifulSoupTransformer

    loader = AsyncChromiumLoader([url])
    docs = loader.load()

    bs_transformer = BeautifulSoupTransformer()
    docs_transformed = bs_transformer.transform_documents(
        docs,
        tags_to_extract=["p", "h1", "h2", "h3", "li"]
    )

    print(f"✅ Loaded website: {url}")
    return docs_transformed


# ─────────────────────────────────────
# 5. Main Loader
# ─────────────────────────────────────
def load_file(uploaded_file=None, url=None):
    documents = []

    if url:
        documents = load_website(url)

    elif uploaded_file:
        # Handle both Streamlit (.name) and FastAPI (.filename)
        file_name = getattr(uploaded_file, "name", None) or getattr(uploaded_file, "filename", "")
        file_type = file_name.split(".")[-1].lower()

        if file_type == "pdf":
            documents = load_pdf(uploaded_file)
        elif file_type in ["docx", "doc"]:
            documents = load_docx(uploaded_file)
        elif file_type == "txt":
            documents = load_txt(uploaded_file)
        else:
            raise ValueError(f"❌ Unsupported file type: {file_type}")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )
    chunks = splitter.split_documents(documents)
    print(f"✅ Total chunks: {len(chunks)}")
    return chunks