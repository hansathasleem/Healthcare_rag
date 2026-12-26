from google import genai

from app.config import GEMINI_API_KEY, GEMINI_MODEL


# Create Gemini client
client = genai.Client(api_key=GEMINI_API_KEY)
# Rewrite follow-up questions into standalone questions
def rewrite_query(userquery, history):

    prompt = f"""
    You are a query rewriting assistant for a
    Healthcare Policy RAG system.

    Your task is to rewrite the current user question
    into a standalone question using conversation history.

    Rules:
    1. Resolve references such as they, their, it,
       those and that using conversation history.
    2. Do not answer the question.
    3. Do not add facts that are not in the conversation.
    4. If the question is already clear, return it unchanged.
    5. If the reference is ambiguous, return the original
       question unchanged.
    6. Return only the rewritten question.

    Conversation History:
    {history}

    Current User Question:
    {userquery}

    Standalone Search Question:
    """

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt
    )

    rewritten_question = (response.text or "").strip()

    if not rewritten_question:
        return userquery

    return rewritten_question

# Generate answer using retrieved context and conversation history
def generate_answer(userquery, context, history=None, search_query=None):
   print("Original Question:", userquery)
   print("Rewritten Question:", search_query)
   print("Conversation History:", history)
   if history is None:
        history = []

   prompt = f"""
    You are a Healthcare Policy Assistant.

    Answer the user's question using ONLY the
    provided healthcare document context.

    Rules:
    1. Do not invent information.
    2. Do not use outside knowledge.
    3. Use conversation history only to understand
       references and follow-up questions.
    4. Use the rewritten standalone question to understand
        the meaning of the original follow-up question.
      Use the Rewritten Standalone Question as the
      actual question to answer.

      The Original User Question is provided only
      for conversational context.

      Do not say the question is ambiguous if the
      rewritten question clearly identifies the subject.
    5. The healthcare document context is the only
       source of factual policy information.
    6. If the context contains partially relevant
      information, explain what is available and
      clearly mention what is not specified.
   7. If the context contains no relevant information,
      respond exactly: NO DATA FOUND.
    8. Include the source document and page number
       when available.
    9. Do not make medical diagnoses or treatment
       recommendations.
    Previous Conversation:
    {history}

    Retrieved Healthcare Context:
    {context}

    Original User Question:
    {userquery}

    Rewritten Standalone Question:
    {search_query}

    Answer:
    """

   response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt
    )

   return response.text