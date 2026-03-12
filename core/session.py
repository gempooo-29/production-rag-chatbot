# core/session.py

import uuid
from datetime import datetime
from core.embedder import create_vectorstore, get_retriever
from core.loader import load_file


# ─────────────────────────────────────
# Session Storage (in-memory)
# ─────────────────────────────────────
sessions = {}


# ─────────────────────────────────────
# 1. Create New Session
# ─────────────────────────────────────
def create_session():
    """
    Create a unique session for each user
    Returns session_id
    """
    session_id = str(uuid.uuid4())

    sessions[session_id] = {
        "session_id": session_id,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "vectorstore": None,
        "retriever": None,
        "chat_history": [],
        "documents_loaded": []
    }

    print(f"✅ Session created: {session_id}")
    return session_id


# ─────────────────────────────────────
# 2. Get Session
# ─────────────────────────────────────
def get_session(session_id):
    """
    Get existing session by ID
    """
    if session_id not in sessions:
        raise ValueError(f"❌ Session not found: {session_id}")
    return sessions[session_id]


# ─────────────────────────────────────
# 3. Load Document into Session
# ─────────────────────────────────────
def load_document_to_session(session_id, uploaded_file=None, url=None):
    """
    Load a document or URL into a specific session
    Each user has their own vectorstore
    """
    session = get_session(session_id)

    # Load and chunk document
    chunks = load_file(uploaded_file=uploaded_file, url=url)

    # Create vectorstore for this session
    vectorstore = create_vectorstore(chunks)
    retriever = get_retriever(vectorstore)

    # Save to session
    session["vectorstore"] = vectorstore
    session["retriever"] = retriever

    # Track loaded documents
    doc_name = url if url else getattr(uploaded_file, "name", getattr(uploaded_file, "filename", "uploaded_file"))
    session["documents_loaded"].append({
        "name": doc_name,
        "chunks": len(chunks),
        "loaded_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })

    print(f"✅ Document loaded to session {session_id}: {doc_name}")
    return len(chunks)


# ─────────────────────────────────────
# 4. Add Message to Chat History
# ─────────────────────────────────────
def add_message(session_id, role, content):
    """
    role: 'user' or 'assistant'
    """
    session = get_session(session_id)
    session["chat_history"].append({
        "role": role,
        "content": content,
        "timestamp": datetime.now().strftime("%H:%M:%S")
    })


# ─────────────────────────────────────
# 5. Get Chat History
# ─────────────────────────────────────
def get_chat_history(session_id):
    session = get_session(session_id)
    return session["chat_history"]


# ─────────────────────────────────────
# 6. Clear Session
# ─────────────────────────────────────
def clear_session(session_id):
    """
    Clear chat history and documents for a session
    """
    if session_id in sessions:
        sessions[session_id]["vectorstore"] = None
        sessions[session_id]["retriever"] = None
        sessions[session_id]["chat_history"] = []
        sessions[session_id]["documents_loaded"] = []
        print(f"✅ Session cleared: {session_id}")


# ─────────────────────────────────────
# 7. Delete Session
# ─────────────────────────────────────
def delete_session(session_id):
    if session_id in sessions:
        del sessions[session_id]
        print(f"✅ Session deleted: {session_id}")


# ─────────────────────────────────────
# 8. Get All Active Sessions
# ─────────────────────────────────────
def get_active_sessions():
    return {
        "total_sessions": len(sessions),
        "sessions": [
            {
                "session_id": s["session_id"],
                "created_at": s["created_at"],
                "documents": s["documents_loaded"],
                "messages": len(s["chat_history"])
            }
            for s in sessions.values()
        ]
    }