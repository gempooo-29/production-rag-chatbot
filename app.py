# app.py

import streamlit as st
import requests

# ─────────────────────────────────────
# Config
# ─────────────────────────────────────
API_URL = "http://localhost:8000"

st.set_page_config(
    page_title="Production RAG Chatbot",
    page_icon="🤖",
    layout="wide"
)

# ─────────────────────────────────────
# Header
# ─────────────────────────────────────
st.title("🤖 Production RAG Chatbot")
st.markdown("Powered by **Groq** • **LangChain** • **FAISS** • **FastAPI**")
st.divider()

# ─────────────────────────────────────
# Session State Init
# ─────────────────────────────────────
if "sessions_list" not in st.session_state:
    st.session_state.sessions_list = {}
if "current_session" not in st.session_state:
    st.session_state.current_session = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "document_loaded" not in st.session_state:
    st.session_state.document_loaded = False
if "document_name" not in st.session_state:
    st.session_state.document_name = None


# ─────────────────────────────────────
# Helper Functions
# ─────────────────────────────────────
def create_session():
    response = requests.post(f"{API_URL}/session/create")
    return response.json()["session_id"]

def upload_file(session_id, file):
    files = {"file": (file.name, file.getvalue(), file.type)}
    data = {"session_id": session_id}
    response = requests.post(f"{API_URL}/upload/file", files=files, data=data)
    return response.json()

def upload_url(session_id, url):
    response = requests.post(
        f"{API_URL}/upload/url",
        json={"session_id": session_id, "url": url}
    )
    return response.json()

def ask_question(session_id, question):
    response = requests.post(
        f"{API_URL}/chat/ask",
        json={"session_id": session_id, "question": question}
    )
    return response.json()

def clear_session(session_id):
    requests.delete(f"{API_URL}/session/clear/{session_id}")


# ─────────────────────────────────────
# Sidebar
# ─────────────────────────────────────
with st.sidebar:
    st.header("⚙️ Session Manager")

    # Create New Session
    session_name = st.text_input(
        "Session Name",
        placeholder="e.g. AI Research, Project Docs..."
    )

    if st.button("➕ Create New Session", use_container_width=True):
        if session_name.strip() == "":
            st.warning("⚠️ Please enter a session name!")
        else:
            with st.spinner("Creating session..."):
                # Save current session state before switching
                if st.session_state.current_session:
                    current = st.session_state.current_session
                    st.session_state.sessions_list[current]["chat_history"] = st.session_state.chat_history
                    st.session_state.sessions_list[current]["document_loaded"] = st.session_state.document_loaded
                    st.session_state.sessions_list[current]["document_name"] = st.session_state.document_name

                session_id = create_session()
                st.session_state.sessions_list[session_name] = {
                    "session_id": session_id,
                    "document_name": None,
                    "document_loaded": False,
                    "chat_history": []
                }
                st.session_state.current_session = session_name
                st.session_state.chat_history = []
                st.session_state.document_loaded = False
                st.session_state.document_name = None
                st.success(f"✅ '{session_name}' created!")
                st.rerun()

    st.divider()

    # Switch Between Sessions
    if st.session_state.sessions_list:
        st.subheader("🔄 My Sessions")
        for name, data in st.session_state.sessions_list.items():
            col1, col2 = st.columns([3, 1])
            with col1:
                is_active = name == st.session_state.current_session
                label = f"{'✅' if is_active else '⚪'} {name}"
                if st.button(label, use_container_width=True, key=f"switch_{name}"):
                    # Save current session
                    if st.session_state.current_session:
                        current = st.session_state.current_session
                        st.session_state.sessions_list[current]["chat_history"] = st.session_state.chat_history
                        st.session_state.sessions_list[current]["document_loaded"] = st.session_state.document_loaded
                        st.session_state.sessions_list[current]["document_name"] = st.session_state.document_name

                    # Load selected session
                    st.session_state.current_session = name
                    st.session_state.chat_history = data["chat_history"]
                    st.session_state.document_loaded = data["document_loaded"]
                    st.session_state.document_name = data["document_name"]
                    st.rerun()

            with col2:
                if st.button("🗑️", key=f"delete_{name}"):
                    clear_session(data["session_id"])
                    del st.session_state.sessions_list[name]
                    if st.session_state.current_session == name:
                        st.session_state.current_session = None
                        st.session_state.chat_history = []
                        st.session_state.document_loaded = False
                        st.session_state.document_name = None
                    st.rerun()

    st.divider()

    # Current Session Info
    if st.session_state.current_session:
        st.subheader("📄 Active Session")
        st.info(f"**{st.session_state.current_session}**")
        if st.session_state.document_loaded:
            st.success(f"✅ {st.session_state.document_name}")
        else:
            st.warning("⚠️ No document loaded")

    st.divider()

    # Admin
    st.header("📊 Admin")
    if st.button("👁️ Active Sessions", use_container_width=True):
        response = requests.get(f"{API_URL}/admin/sessions")
        data = response.json()
        st.metric("Total Sessions", data["total_sessions"])


# ─────────────────────────────────────
# Main Area — Tabs
# ─────────────────────────────────────
tab1, tab2 = st.tabs(["📂 Load Document", "💬 Chat"])


# ═════════════════════════════════════
# TAB 1 — Load Document
# ═════════════════════════════════════
with tab1:
    st.header("📂 Load Your Document")

    if st.session_state.current_session is None:
        st.warning("⚠️ Please create a session first from the sidebar!")
    else:
        input_type = st.radio(
            "Choose input type:",
            ["📄 Upload File", "🌐 Website URL"],
            horizontal=True
        )

        st.divider()

        current_session_id = st.session_state.sessions_list[
            st.session_state.current_session
        ]["session_id"]

        if input_type == "📄 Upload File":
            uploaded_file = st.file_uploader(
                "Upload your document",
                type=["pdf", "docx", "txt"],
            )

            if uploaded_file:
                st.info(f"📄 File: **{uploaded_file.name}**")
                if st.button("⚡ Process File", use_container_width=True):
                    with st.spinner("⏳ Processing..."):
                        result = upload_file(current_session_id, uploaded_file)
                    if "chunks" in result:
                        st.success(f"✅ Done! {result['chunks']} chunks created")
                        st.session_state.document_loaded = True
                        st.session_state.document_name = uploaded_file.name
                        st.session_state.sessions_list[st.session_state.current_session]["document_loaded"] = True
                        st.session_state.sessions_list[st.session_state.current_session]["document_name"] = uploaded_file.name
                        st.rerun()
                    else:
                        st.error(f"❌ {result.get('detail', 'Unknown error')}")

        elif input_type == "🌐 Website URL":
            url = st.text_input("Enter website URL", placeholder="https://example.com")

            if url:
                if st.button("⚡ Load URL", use_container_width=True):
                    with st.spinner("⏳ Loading website..."):
                        result = upload_url(current_session_id, url)
                    if "chunks" in result:
                        st.success(f"✅ Done! {result['chunks']} chunks created")
                        st.session_state.document_loaded = True
                        st.session_state.document_name = url
                        st.session_state.sessions_list[st.session_state.current_session]["document_loaded"] = True
                        st.session_state.sessions_list[st.session_state.current_session]["document_name"] = url
                        st.rerun()
                    else:
                        st.error(f"❌ {result.get('detail', 'Unknown error')}")


# ═════════════════════════════════════
# TAB 2 — Chat
# ═════════════════════════════════════
with tab2:
    st.header("💬 Chat with Your Document")

    if st.session_state.current_session is None:
        st.warning("⚠️ Please create a session first from the sidebar!")

    elif not st.session_state.document_loaded:
        st.warning("⚠️ Please load a document in Tab 1 first!")

    else:
        current_session_id = st.session_state.sessions_list[
            st.session_state.current_session
        ]["session_id"]

        st.success(f"💬 Chatting with: **{st.session_state.document_name}**")
        st.divider()

        # Display chat history
        for msg in st.session_state.chat_history:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        # Chat input
        question = st.chat_input("Ask anything about your document...")

        if question:
            st.session_state.chat_history.append({
                "role": "user",
                "content": question
            })
            with st.chat_message("user"):
                st.markdown(question)

            with st.chat_message("assistant"):
                with st.spinner("🤔 Thinking..."):
                    result = ask_question(current_session_id, question)

                if "answer" in result:
                    answer = result["answer"]
                    st.markdown(answer)

                    if result.get("sources"):
                        with st.expander("📚 View Sources"):
                            for i, source in enumerate(result["sources"]):
                                st.markdown(f"**Chunk {i+1}:**")
                                st.markdown(source)
                                st.divider()

                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": answer
                    })

                    # Save chat history to session
                    st.session_state.sessions_list[
                        st.session_state.current_session
                    ]["chat_history"] = st.session_state.chat_history

                else:
                    st.error(f"❌ {result.get('detail', 'Unknown error')}")