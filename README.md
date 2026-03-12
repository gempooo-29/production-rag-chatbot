# 🤖 Production RAG Chatbot

A production-ready multi-user RAG (Retrieval Augmented Generation) chatbot powered by Groq, LangChain, FAISS, and FastAPI.

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![LangChain](https://img.shields.io/badge/LangChain-latest-green)
![Groq](https://img.shields.io/badge/Groq-Llama3-orange)
![FastAPI](https://img.shields.io/badge/FastAPI-latest-teal)
![Streamlit](https://img.shields.io/badge/Streamlit-latest-red)

---

## ✨ What Makes This Different

| Feature | Basic RAG | This Project |
|---------|-----------|--------------|
| Multi-user | ❌ | ✅ |
| Multi-source | ❌ | ✅ |
| FastAPI Backend | ❌ | ✅ |
| MMR Retrieval | ❌ | ✅ |
| Groq Speed | ❌ | ✅ |
| Session Management | ❌ | ✅ |

---

## ✨ Features

- 👥 **Multi-user Sessions** — each user has isolated data & chat history
- 📂 **Multi-source Loading** — PDF, DOCX, TXT, and Website URLs
- ⚡ **Groq LLM** — fastest LLM inference in the world (free)
- 🎯 **MMR Retrieval** — smarter search, more accurate answers
- 🏗️ **FastAPI Backend** — production-ready REST API
- 💬 **Chat Interface** — conversational Q&A over your documents

---

## 🛠️ Tech Stack

| Component | Tool |
|-----------|------|
| 🧠 LLM | Groq (Llama 3.3) |
| 📐 Embeddings | HuggingFace (all-MiniLM-L6-v2) |
| 🗄️ Vector Store | FAISS + MMR |
| ⛓️ Framework | LangChain |
| 🔌 Backend | FastAPI |
| 🎨 Frontend | Streamlit |

---

## 🏗️ Project Structure
```
production-rag-chatbot/
│
├── main.py                 # FastAPI backend
├── app.py                  # Streamlit frontend
├── .env                    # API keys
├── requirements.txt        
│
└── core/
    ├── loader.py           # PDF, DOCX, TXT, Website loader
    ├── embedder.py         # HuggingFace embeddings + FAISS + MMR
    ├── rag_chain.py        # RAG chain with Groq
    └── session.py          # Multi-user session management
```

---

## 🔄 How It Works
```
👤 User uploads PDF/DOCX/TXT or pastes URL
              ↓
      Loader reads & splits into chunks
              ↓
      HuggingFace converts chunks → vectors
              ↓
      FAISS stores vectors per user session
              ↓
👤 User asks a question
              ↓
      MMR finds top 8 most relevant chunks
              ↓
      Groq generates accurate answer ⚡
              ↓
👤 User sees answer + sources ✅
```

---

## 🚀 Installation & Setup

### 1. Clone the repository
```bash
git clone https://github.com/gempooo-29/production-rag-chatbot.git
cd production-rag-chatbot
```

### 2. Create virtual environment
```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Setup environment variables
Create a `.env` file:
```
GROQ_API_KEY=your_groq_api_key_here
```
Get your free Groq API key at 👉 https://console.groq.com

### 5. Run the app

Terminal 1 — FastAPI Backend:
```bash
python main.py
```

Terminal 2 — Streamlit Frontend:
```bash
streamlit run app.py
```

Open 👉 http://localhost:8501

---

## 📖 How To Use

### 1️⃣ Create a Session
- Type a session name in the sidebar
- Click **➕ Create New Session**

### 2️⃣ Load a Document
- Go to **📂 Load Document** tab
- Upload PDF, DOCX, or TXT — or paste a website URL
- Click **⚡ Process**

### 3️⃣ Start Chatting
- Go to **💬 Chat** tab
- Ask anything about your document!

### 4️⃣ Multiple Sessions
- Create multiple sessions for different topics
- Switch between them anytime from the sidebar

---

## 🔒 Privacy & Security

- ✅ Each user session is completely isolated
- ✅ Only Groq API receives your questions
- ✅ Documents are processed locally

---

## 👨‍💻 Author

Made with ❤️ by [gempooo-29](https://github.com/gempooo-29)
