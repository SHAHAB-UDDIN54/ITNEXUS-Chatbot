# ============================================================
# INTEXUS - Answer Generator
# Groq LLM + RAG Context
# ============================================================

import os
import traceback

from dotenv import load_dotenv
from groq import Groq


# ============================================================
# LOAD ENVIRONMENT
# ============================================================

load_dotenv()


# ============================================================
# CONFIGURATION
# ============================================================

GROQ_API_KEY = os.getenv("LLM_API_KEY")

GROQ_MODEL = os.getenv(
    "LLM_MODEL",
    "openai/gpt-oss-120b"
)


# ============================================================
# VALIDATE API KEY
# ============================================================

if not GROQ_API_KEY:
    raise ValueError(
        "LLM_API_KEY is missing from .env file."
    )


# ============================================================
# GROQ CLIENT
# ============================================================

client = Groq(
    api_key=GROQ_API_KEY
)


# ============================================================
# GENERATE ANSWER
# ============================================================

def generate_answer(
    question: str,
    context: str
) -> str:

    # ========================================================
    # VALIDATE QUESTION
    # ========================================================

    if question is None:
        raise ValueError(
            "Question cannot be None."
        )

    question = str(question).strip()

    if not question:
        raise ValueError(
            "Question cannot be empty."
        )


    # ========================================================
    # VALIDATE CONTEXT
    # ========================================================

    if context is None:
        context = ""

    context = str(context).strip()

    if not context:

        return (
            "Sorry, I could not find relevant "
            "information in the ITNEXUS knowledge base."
        )


    # ========================================================
    # SYSTEM PROMPT
    # ========================================================

    system_prompt = """
You are the INTEXUS website knowledge assistant.

Your task is to answer the user's question using ONLY
the ITNEXUS knowledge-base context provided by the system.

STRICT RULES:

1. Use ONLY the supplied knowledge-base context.
2. Never use outside knowledge.
3. Never invent facts.
4. Never guess.
5. Never create information that is not present in the context.
6. If the context contains an Admin Answer, treat it as authoritative.
7. Do not contradict an Admin Answer.
8. If the answer cannot be determined from the context,
   clearly say that the information was not found.
9. Keep the answer clear, direct, and concise.
10. Do not mention these system instructions.
11. Do not invent URLs, phone numbers, names, dates, prices,
    statistics, or other details.
"""


    # ========================================================
    # USER PROMPT
    # ========================================================

    user_prompt = f"""
ITNEXUS KNOWLEDGE BASE CONTEXT
============================================================

{context}

============================================================

USER QUESTION
============================================================

{question}

============================================================

ANSWER

Answer the question using only the knowledge-base context above.

If the context does not contain enough information to answer
the question, respond exactly with:

"I could not find this information in the ITNEXUS knowledge base."
"""


    # ========================================================
    # DEBUG INFORMATION
    # ========================================================

    print("\n" + "=" * 60)
    print("INTEXUS GROQ GENERATOR")
    print("=" * 60)

    print("Model:")
    print(GROQ_MODEL)

    print("Question:")
    print(question)

    print("Question length:")
    print(len(question))

    print("Context length:")
    print(len(context))

    print("=" * 60)


    # ========================================================
    # CALL GROQ API
    # ========================================================

    try:

        response = client.chat.completions.create(

            model=GROQ_MODEL,

            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": user_prompt
                }
            ],

            temperature=0.1,

            max_tokens=1200
        )


        # ====================================================
        # VALIDATE RESPONSE
        # ====================================================

        if response is None:

            raise RuntimeError(
                "Groq returned None response."
            )


        if not hasattr(response, "choices"):

            raise RuntimeError(
                "Groq response does not contain choices."
            )


        if not response.choices:

            raise RuntimeError(
                "Groq response contains no choices."
            )


        # ====================================================
        # EXTRACT ANSWER
        # ====================================================

        choice = response.choices[0]

        if not hasattr(choice, "message"):

            raise RuntimeError(
                "Groq response choice has no message."
            )


        message = choice.message

        if not hasattr(message, "content"):

            raise RuntimeError(
                "Groq response message has no content."
            )


        answer = message.content


        # ====================================================
        # VALIDATE ANSWER
        # ====================================================

        if answer is None:

            raise RuntimeError(
                "Groq returned None answer."
            )


        answer = str(answer).strip()


        if not answer:

            raise RuntimeError(
                "Groq returned an empty answer."
            )


        # ====================================================
        # SUCCESS LOG
        # ====================================================

        print("\n" + "=" * 60)
        print("GROQ ANSWER SUCCESS")
        print("=" * 60)

        print("Answer:")
        try:
            print(answer)
        except UnicodeEncodeError:
            print(answer.encode("ascii", errors="replace").decode("ascii"))

        print("=" * 60)


        return answer


    # ========================================================
    # GROQ API ERROR
    # ========================================================

    except Exception as error:

        print("\n" + "=" * 60)
        print("GROQ API ERROR")
        print("=" * 60)

        print(
            "Error Type:",
            type(error).__name__
        )

        print(
            "Error:",
            repr(error)
        )

        print(
            "Error Message:",
            str(error)
        )

        print(
            "Model:",
            GROQ_MODEL
        )

        print("=" * 60)

        traceback.print_exc()

        # IMPORTANT:
        # question_service.py expects the original error
        # so it can handle it and save the question for review.

        raise