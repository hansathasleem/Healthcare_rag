from app.retrieval.search import similarity_search
from app.generation.gemini_llm import generate_answer
from app.ingestion.pipeline import process_documents
from app.embeddings.embedding_model import generate_embeddings
from app.vectorstore.faiss_store import vector_database
from app.retrieval.search import similarity_search

from app.generation.gemini_llm import (
    generate_answer,
    rewrite_query
)

# Answer user question
def answer_question(userquery, index, chunks, history=None):

    # Initialize conversation history
    if history is None:
        history = []

    # Step 1: Rewrite the question if history exists
    if history:
        search_query = rewrite_query(userquery, history)
    else:
        search_query = userquery

    print("Original question:", userquery)
    print("Search question:", search_query)

    # Step 2: Retrieve relevant document chunks
    results = similarity_search(
        search_query,
        index,
        chunks,
        top_k=3
    )
    print("\nRetrieved Results:")

    for result in results:
        print("Source:", result["source"])
        print("Page:", result.get("page"))
        print("Content:", result["text"])
        print("-------------------")
    if not results:
        return {
            "answer": "NO DATA FOUND",
            "sources": []
        }

    # Step 3: Prepare context for Gemini
    context_parts = []

    for result in results:

        context_parts.append(
            f"""
            Source: {result['source']}
            Page: {result.get('page')}
            Sheet: {result.get('sheet')}

            Content:
            {result['text']}
            """
        )

    context = "\n".join(context_parts)

    # Step 4: Generate answer using original question,
    # retrieved context and conversation history
    answer = generate_answer(
        userquery,
        context,
        history,
        search_query
    )

    # Step 5: Collect source information
    sources = []

    for result in results:

        sources.append({
            "source": result["source"],
            "page": result.get("page"),
            "sheet": result.get("sheet")
        })

    return {
        "answer": answer,
        "sources": sources
    }

# Build the healthcare knowledge base
def build_knowledge_base():

    # Step 1: Load and split healthcare documents into chunks
    chunks = process_documents()

    if not chunks:
        raise ValueError("No document chunks found!")

    # Step 2: Extract text from each chunk
    texts = [chunk["text"] for chunk in chunks]

    # Step 3: Generate embeddings
    embeddings = generate_embeddings(texts)

    # Step 4: Create FAISS vector database
    index = vector_database(embeddings)

    print("Healthcare knowledge base created!")
    print("Total chunks:", len(chunks))

    # Step 5: Return FAISS index and document chunks
    return index, chunks