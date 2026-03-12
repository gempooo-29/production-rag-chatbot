# main.py

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import uvicorn

from core.session import (
    create_session,
    load_document_to_session,
    add_message,
    get_chat_history,
    get_active_sessions,
    clear_session,
    delete_session,
    get_session
)
from core.rag_chain import ask_question

app = FastAPI(
    title="Production RAG Chatbot API",
    description="Multi-user RAG system powered by Groq & LangChain",
    version="1.0.0"
)

# ─────────────────────────────────────
# CORS — allow Streamlit to connect
# ─────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)


# ─────────────────────────────────────
# Models
# ─────────────────────────────────────
class QuestionRequest(BaseModel):
    session_id: str
    question: str

class URLRequest(BaseModel):
    session_id: str
    url: str


# ─────────────────────────────────────
# 1. Health Check
# ─────────────────────────────────────
@app.get("/")
def health_check():
    return {
        "status": "✅ API is running",
        "version": "1.0.0"
    }


# ─────────────────────────────────────
# 2. Create Session
# ─────────────────────────────────────
@app.post("/session/create")
def api_create_session():
    session_id = create_session()
    return {
        "session_id": session_id,
        "message": "✅ Session created successfully"
    }


# ─────────────────────────────────────
# 3. Upload File
# ─────────────────────────────────────
@app.post("/upload/file")
async def api_upload_file(
    session_id: str = Form(...),
    file: UploadFile = File(...)
):
    # Validate file type
    allowed = ["pdf", "docx", "doc", "txt"]
    ext = file.filename.split(".")[-1].lower()

    if ext not in allowed:
        raise HTTPException(
            status_code=400,
            detail=f"❌ File type not supported. Allowed: {allowed}"
        )

    try:
        chunks = load_document_to_session(
            session_id=session_id,
            uploaded_file=file
        )
        return {
            "message": f"✅ File uploaded successfully",
            "filename": file.filename,
            "chunks": chunks
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ─────────────────────────────────────
# 4. Load URL
# ─────────────────────────────────────
@app.post("/upload/url")
def api_upload_url(request: URLRequest):
    try:
        chunks = load_document_to_session(
            session_id=request.session_id,
            url=request.url
        )
        return {
            "message": "✅ URL loaded successfully",
            "url": request.url,
            "chunks": chunks
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ─────────────────────────────────────
# 5. Ask Question
# ─────────────────────────────────────
@app.post("/chat/ask")
def api_ask_question(request: QuestionRequest):
    try:
        session = get_session(request.session_id)

        if session["retriever"] is None:
            raise HTTPException(
                status_code=400,
                detail="❌ No document loaded. Please upload a file or URL first."
            )

        # Get answer
        result = ask_question(request.question, session["retriever"])

        # Save to history
        add_message(request.session_id, "user", request.question)
        add_message(request.session_id, "assistant", result["answer"])

        return {
            "answer": result["answer"],
            "sources": [doc.page_content[:200] for doc in result["sources"]]
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ─────────────────────────────────────
# 6. Get Chat History
# ─────────────────────────────────────
@app.get("/chat/history/{session_id}")
def api_get_history(session_id: str):
    try:
        history = get_chat_history(session_id)
        return {
            "session_id": session_id,
            "history": history
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ─────────────────────────────────────
# 7. Clear Session
# ─────────────────────────────────────
@app.delete("/session/clear/{session_id}")
def api_clear_session(session_id: str):
    clear_session(session_id)
    return {"message": f"✅ Session cleared: {session_id}"}


# ─────────────────────────────────────
# 8. Active Sessions (Admin)
# ─────────────────────────────────────
@app.get("/admin/sessions")
def api_active_sessions():
    return get_active_sessions()


# ─────────────────────────────────────
# Run Server
# ─────────────────────────────────────
if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)