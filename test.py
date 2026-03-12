from core.session import (
    create_session,
    load_document_to_session,
    add_message,
    get_chat_history,
    get_active_sessions
)
from core.rag_chain import ask_question

# Create 2 users
print("👤 Creating 2 user sessions...")
user1 = create_session()
user2 = create_session()

# User 1 loads a website
print("\n📄 User 1 loading document...")
load_document_to_session(
    user1,
    url="https://en.wikipedia.org/wiki/Retrieval-augmented_generation"
)

# User 2 loads a different website
print("\n📄 User 2 loading document...")
load_document_to_session(
    user2,
    url="https://en.wikipedia.org/wiki/LangChain"
)

# User 1 asks a question
from core.session import get_session
session1 = get_session(user1)
result1 = ask_question("What is RAG?", session1["retriever"])
add_message(user1, "user", "What is RAG?")
add_message(user1, "assistant", result1["answer"])

# User 2 asks a question
session2 = get_session(user2)
result2 = ask_question("What is LangChain?", session2["retriever"])
add_message(user2, "user", "What is LangChain?")
add_message(user2, "assistant", result2["answer"])

# Show results
print(f"\n👤 User 1 Answer:\n{result1['answer'][:200]}...")
print(f"\n👤 User 2 Answer:\n{result2['answer'][:200]}...")

# Show active sessions
print(f"\n📊 Active Sessions:")
info = get_active_sessions()
print(f"Total: {info['total_sessions']} sessions")
for s in info['sessions']:
    print(f"- {s['session_id'][:8]}... | docs: {len(s['documents'])} | messages: {s['messages']}")