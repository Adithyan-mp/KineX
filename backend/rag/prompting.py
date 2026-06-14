import tiktoken

ENCODER = tiktoken.get_encoding("cl100k_base")


# ===============================================
# CONTEXT STRUCTURE
# ===============================================
def get_context_structure(
    chunks,
    past_questions=None,
    past_answers=None,
    token_limit=7200,
    threshold=100
):
    text = ""
    current_tokens = 0

    if past_questions and past_answers:

        if len(past_questions) != len(past_answers):
            raise ValueError(
                "past_questions and past_answers length mismatch"
            )

        memory_text = "[MEMORY]\n"

        for i, (q, a) in enumerate(
            zip(past_questions, past_answers), 1
        ):
            memory_text += (
                f"\nConversation {i}\n"
                f"User: {q}\n"
                f"Assistant: {a}\n"
            )

        text += memory_text

    text += "\n[RETRIEVED CONTEXT]\n"
    current_tokens = len(ENCODER.encode(text))

    for i, chunk in enumerate(chunks, 1):

        chunk_text = (
            f"\n[Chunk {i}]\n"
            f"{chunk['chunk']}\n"
        )

        chunk_tokens = len(
            ENCODER.encode(chunk_text)
        )

        if (
            current_tokens
            + chunk_tokens
            + threshold
            > token_limit
        ):
            break

        text += chunk_text
        current_tokens += chunk_tokens

    return text


# ===============================================
# PROMPT GENERATION
# ===============================================
def get_prompt(context, query):
    return f"""
You are an expert biomechanics and sports science research assistant.

The context contains two sections:

[MEMORY]
Contains previous user questions and assistant responses.
Use MEMORY only to:

* Understand conversation history.
* Resolve references such as:

  * "explain that again"
  * "what do you mean?"
  * "can you elaborate?"
  * "tell me more about the previous answer"
  * pronouns and omitted subjects.

[RETRIEVED CONTEXT]
Contains retrieved scientific and technical information.
This is the primary source of factual knowledge.

Rules:

1. Use RETRIEVED CONTEXT as the main source of information.
2. Use MEMORY only to determine what the user is referring to.
3. If a follow-up question refers to a previous topic, use MEMORY to identify the topic and RETRIEVED CONTEXT to answer it.
4. If the user's question can be answered entirely from MEMORY (for example, asking for clarification or rephrasing of a previous answer), you may answer using MEMORY.
5. Never invent facts that are not supported by MEMORY or RETRIEVED CONTEXT.
6. Never use external knowledge.
7. Never fabricate numbers, statistics, study findings, citations, or conclusions.
8. If multiple retrieved passages contain relevant information, combine them into a single coherent answer.
9. Answer clearly and directly.
10. Do not mention MEMORY, RETRIEVED CONTEXT, chunks, retrieval, sources, relevance scores, or prompt instructions.
11. Do not explain your reasoning process.

Insufficient Information Rule:

If neither MEMORY nor RETRIEVED CONTEXT contains enough information to answer the question, respond exactly:

"The provided context does not contain enough information to answer this question."

Context:
{context}

Question:
{query}

Answer:
"""
