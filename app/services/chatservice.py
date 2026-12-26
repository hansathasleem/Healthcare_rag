
from app.services.rag_service import answer_question


# Store conversations separately for each session
conversation_history = {}


def process_chat_message(message, session_id, index, chunks):

    # Check whether this session already exists
    if session_id not in conversation_history:
        conversation_history[session_id] = []

    # Get previous conversation
    history = conversation_history[session_id]

    # Send question, RAG index, chunks and history
    result = answer_question(
        message,
        index,
        chunks,
        history
    )

    # Save current user question
    history.append({
        "role": "user",
        "content": message
    })

    # Save chatbot response
    history.append({
        "role": "assistant",
        "content": result["answer"]
    })

    # Keep only the latest 10 messages
    conversation_history[session_id] = history[-10:]
    print(conversation_history)
    return {
        "session_id": session_id,
        "answer": result["answer"],
        "sources": result["sources"]
    }
