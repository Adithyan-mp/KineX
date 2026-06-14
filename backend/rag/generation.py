from rag.models import load_qwen_model, load_groq_model

GROQ_CLIENT = None
QWEN_CLIENT = None


# =====================================
# GROQ GENERATION
# =====================================
def generate_groq(prompt: str) -> str:
    global GROQ_CLIENT

    if GROQ_CLIENT is None:
        GROQ_CLIENT = load_groq_model()

    response = GROQ_CLIENT.chat.completions.create(
        model="llama-3.3-70b-versatile",
        temperature=0,
        max_tokens=1024,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    content = response.choices[0].message.content

    if not content:
        raise ValueError("Groq generation failed")

    return content


# =====================================
# QWEN GENERATION
# =====================================
def generate_qwen(prompt: str) -> str:
    global QWEN_CLIENT

    if QWEN_CLIENT is None:
        QWEN_CLIENT = load_qwen_model()

    response = QWEN_CLIENT.chat_completion(
        model="Qwen/Qwen2.5-7B-Instruct",
        temperature=0,
        max_tokens=1024,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    content = response.choices[0].message.content

    if not content:
        raise ValueError("Qwen generation failed")

    return content