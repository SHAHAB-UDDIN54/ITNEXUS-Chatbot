# ============================================================
# INTEXUS - Question Service
# RAG + Groq + Feedback + Admin Review System
# ============================================================

import traceback

from rag.retriever import search_similar_chunks
from rag.generator import generate_answer
from database.connection import get_db_connection


# ============================================================
# RAG CONFIGURATION
# ============================================================

TOP_K = 5


# ============================================================
# CHECK AI ANSWER
# ============================================================

def is_unanswered_response(answer: str) -> bool:
    """
    Check whether the generated answer indicates that
    the knowledge base does not contain the answer.
    """

    if not answer:
        return True

    text = answer.strip().lower()

    unanswered_phrases = [
        "could not find",
        "couldn't find",
        "cannot find",
        "can't find",

        "not found",
        "was not found",
        "wasn't found",

        "not available",
        "is not available",
        "isn't available",
        "was not available",
        "wasn't available",

        "not enough information",
        "do not have enough information",
        "don't have enough information",

        "insufficient information",
        "insufficient context",
        "not enough context",

        "not mentioned",
        "is not mentioned",
        "isn't mentioned",
        "was not mentioned",
        "wasn't mentioned",

        "does not include",
        "doesn't include",
        "not included",
        "is not included",
        "isn't included",

        "does not contain",
        "doesn't contain",
        "not contained",
        "is not contained",
        "isn't contained",

        "does not provide",
        "doesn't provide",
        "not provided",
        "is not provided",
        "isn't provided",

        "not provided in the context",
        "not available in the context",
        "not mentioned in the context",

        "not in the knowledge base",
        "is not in the knowledge base",
        "isn't in the knowledge base",

        "not available in the knowledge base",
        "is not available in the knowledge base",

        "not mentioned in the knowledge base",
        "is not mentioned in the knowledge base",

        "cannot answer",
        "can't answer",
        "cannot be answered",
        "can't be answered",

        "unable to answer",
        "unable to determine",

        "cannot determine",
        "can't determine",

        "i don't know",
        "i do not know",

        "i'm not sure",
        "i am not sure",

        "no information available",
        "no relevant information",

        "cannot verify",
        "can't verify",
        "unable to verify",

        "the available information is insufficient",
        "the available context is insufficient",
    ]

    for phrase in unanswered_phrases:
        if phrase in text:
            return True

    return False


# ============================================================
# SAVE QUESTION FOR ADMIN REVIEW
# ============================================================

def save_review_question(
    question: str,
    answer: str = None
) -> bool:

    conn = None
    cursor = None

    try:

        print("\nSaving question for Admin Review...")

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO review_questions
                (question, answer, status)
            VALUES
                (%s, %s, 'pending');
            """,
            (
                question,
                answer
            )
        )

        conn.commit()

        print(
            "Review question saved successfully."
        )

        return True

    except Exception as error:

        if conn:
            conn.rollback()

        print("\nReview Question Database Error:")
        print("Error Type:", type(error).__name__)
        print("Error:", repr(error))

        traceback.print_exc()

        return False

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()


# ============================================================
# BUILD CONTEXT FROM RETRIEVER RESULTS
# ============================================================

def build_context(results):

    context_parts = []
    sources = []

    print("\nBuilding RAG context...")

    for index, result in enumerate(results, start=1):

        print(
            f"\nProcessing retrieved result #{index}"
        )

        # ----------------------------------------------------
        # Retriever result must be dictionary
        # ----------------------------------------------------

        if not isinstance(result, dict):

            print(
                "WARNING: Invalid retriever result type:",
                type(result).__name__
            )

            print(
                "Result:",
                repr(result)
            )

            continue

        # ----------------------------------------------------
        # Extract values
        # ----------------------------------------------------

        record_id = result.get("id")

        content = result.get(
            "content",
            ""
        )

        metadata = result.get(
            "metadata",
            {}
        )

        similarity = result.get(
            "similarity",
            0.0
        )

        # ----------------------------------------------------
        # Validate content
        # ----------------------------------------------------

        if content is None:
            content = ""

        if not isinstance(content, str):
            content = str(content)

        content = content.strip()

        if not content:

            print(
                "WARNING: Empty content. Skipping result."
            )

            continue

        # ----------------------------------------------------
        # Validate metadata
        # ----------------------------------------------------

        if not isinstance(metadata, dict):
            metadata = {}

        # ----------------------------------------------------
        # Validate similarity
        # ----------------------------------------------------

        try:
            similarity = float(similarity)

        except (
            TypeError,
            ValueError
        ):

            similarity = 0.0

        # ----------------------------------------------------
        # Add content
        # ----------------------------------------------------

        context_parts.append(content)

        # ----------------------------------------------------
        # Add source information
        # ----------------------------------------------------

        source = {
            "id": record_id,
            "similarity": round(
                similarity,
                4
            ),
            "title": metadata.get(
                "title",
                "ITNEXUS"
            ),
            "source_url": metadata.get(
                "source_url",
                ""
            )
        }

        sources.append(source)

        print(
            "Result accepted:"
        )

        print(
            "  ID:",
            record_id
        )

        print(
            "  Similarity:",
            round(similarity, 4)
        )

    # --------------------------------------------------------
    # Final context
    # --------------------------------------------------------

    context = "\n\n".join(
        context_parts
    )

    print("\nContext building complete.")

    print(
        "Usable chunks:",
        len(context_parts)
    )

    print(
        "Context length:",
        len(context),
        "characters"
    )

    return context, sources


# ============================================================
# PROCESS USER QUESTION
# ============================================================

def process_question(question: str):

    # ========================================================
    # CLEAN QUESTION
    # ========================================================

    if question is None:
        question = ""

    question = str(question).strip()

    # ========================================================
    # EMPTY QUESTION
    # ========================================================

    if not question:

        return {
            "answer": "Question cannot be empty.",
            "sources": [],
            "review_required": False,
            "status": "error"
        }

    # ========================================================
    # START
    # ========================================================

    print("\n" + "=" * 60)
    print("INTEXUS RAG QUESTION")
    print("=" * 60)

    print(
        "Question:"
    )

    print(
        question
    )

    try:

        # ====================================================
        # STEP 1 - RETRIEVAL
        # ====================================================

        print(
            "\nSearching knowledge base..."
        )

        print(
            "TOP_K:",
            TOP_K
        )

        results = search_similar_chunks(
            question=question,
            top_k=TOP_K
        )

        # ----------------------------------------------------
        # Validate results
        # ----------------------------------------------------

        if results is None:

            print(
                "\nRetriever returned None."
            )

            results = []

        print(
            "\nRetriever returned:",
            len(results),
            "results"
        )

        # ====================================================
        # STEP 2 - NO RESULTS
        # ====================================================

        if not results:

            print(
                "\nNo relevant information found."
            )

            review_answer = (
                "Sorry, I could not find relevant "
                "information in the ITNEXUS "
                "knowledge base."
            )

            save_review_question(
                question=question,
                answer=review_answer
            )

            return {
                "answer": review_answer,
                "sources": [],
                "review_required": True,
                "status": "review_required"
            }

        # ====================================================
        # STEP 3 - BUILD CONTEXT
        # ====================================================

        context, sources = build_context(
            results
        )

        # ====================================================
        # STEP 4 - CHECK CONTEXT
        # ====================================================

        if not context.strip():

            print(
                "\nERROR: Retrieved results contain "
                "no usable content."
            )

            review_answer = (
                "Sorry, I could not find relevant "
                "information in the ITNEXUS "
                "knowledge base."
            )

            save_review_question(
                question=question,
                answer=review_answer
            )

            return {
                "answer": review_answer,
                "sources": sources,
                "review_required": True,
                "status": "review_required"
            }

        # ====================================================
        # STEP 5 - GENERATE ANSWER
        # ====================================================

        print("\n" + "=" * 60)
        print("GENERATING ANSWER")
        print("=" * 60)

        print(
            "Calling generate_answer()..."
        )

        print(
            "Question length:",
            len(question)
        )

        print(
            "Context length:",
            len(context)
        )

        try:

            answer = generate_answer(
                question=question,
                context=context
            )

        except Exception as generator_error:

            print("\n" + "=" * 60)
            print("GROQ / GENERATOR ERROR")
            print("=" * 60)

            print(
                "Error Type:",
                type(generator_error).__name__
            )

            print(
                "Error:",
                repr(generator_error)
            )

            traceback.print_exc()

            raise

        # ====================================================
        # STEP 6 - VALIDATE ANSWER
        # ====================================================

        if answer is None:

            raise RuntimeError(
                "Generator returned None."
            )

        if not isinstance(answer, str):

            answer = str(answer)

        answer = answer.strip()

        print("\nGenerated Answer:")
        print(answer)

        if not answer:

            raise RuntimeError(
                "Generator returned an empty answer."
            )

        # ====================================================
        # STEP 7 - CHECK UNANSWERED
        # ====================================================

        if is_unanswered_response(answer):

            print(
                "\nAI could not answer from "
                "the knowledge base."
            )

            review_answer = (
                "Sorry, I could not find a "
                "reliable answer in the "
                "ITNEXUS knowledge base."
            )

            saved = save_review_question(
                question=question,
                answer=review_answer
            )

            if saved:

                print(
                    "Question sent to Admin Review."
                )

            return {
                "answer": review_answer,
                "sources": sources,
                "review_required": True,
                "status": "review_required"
            }

        # ====================================================
        # STEP 8 - SUCCESS
        # ====================================================

        print("\n" + "=" * 60)
        print("INTEXUS RAG SUCCESS")
        print("=" * 60)

        print(
            "Answer generated successfully."
        )

        print(
            "Sources:",
            len(sources)
        )

        return {
            "answer": answer,
            "sources": sources,
            "review_required": False,
            "status": "success"
        }

    # ========================================================
    # GLOBAL ERROR HANDLING
    # ========================================================

    except Exception as error:

        print("\n" + "=" * 60)
        print("INTEXUS RAG QUESTION ERROR")
        print("=" * 60)

        print(
            "Error Type:",
            type(error).__name__
        )

        print(
            "Error repr:",
            repr(error)
        )

        print(
            "Error string:",
            str(error)
        )

        print("\nFULL TRACEBACK:")

        traceback.print_exc()

        print("=" * 60)

        # ----------------------------------------------------
        # Error answer
        # ----------------------------------------------------

        error_answer = (
            "Unable to generate an answer "
            "from the ITNEXUS knowledge base."
        )

        # ----------------------------------------------------
        # Save for admin review
        # ----------------------------------------------------

        try:

            saved = save_review_question(
                question=question,
                answer=error_answer
            )

            if saved:

                print(
                    "Question saved for Admin Review "
                    "after system error."
                )

            else:

                print(
                    "Question could not be saved "
                    "after system error."
                )

        except Exception as review_error:

            print(
                "\nAdmin Review Save Error:"
            )

            print(
                "Error Type:",
                type(review_error).__name__
            )

            print(
                "Error:",
                repr(review_error)
            )

            traceback.print_exc()

        return {
            "answer": error_answer,
            "sources": [],
            "review_required": True,
            "status": "error"
        }


# ============================================================
# PROCESS FEEDBACK
# ============================================================

def process_feedback(
    question: str,
    answer: str,
    feedback: str
):

    # ========================================================
    # CLEAN INPUT
    # ========================================================

    question = (
        str(question).strip()
        if question is not None
        else ""
    )

    answer = (
        str(answer).strip()
        if answer is not None
        else ""
    )

    feedback = (
        str(feedback).strip().lower()
        if feedback is not None
        else ""
    )

    # ========================================================
    # VALIDATE QUESTION
    # ========================================================

    if not question:

        return {
            "status": "error",
            "message": "Question cannot be empty."
        }

    # ========================================================
    # VALIDATE FEEDBACK
    # ========================================================

    if feedback not in (
        "yes",
        "no"
    ):

        return {
            "status": "error",
            "message": "Feedback must be yes or no."
        }

    # ========================================================
    # SAVE FEEDBACK
    # ========================================================

    conn = None
    cursor = None

    try:

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO feedback
                (question, answer, feedback)
            VALUES
                (%s, %s, %s);
            """,
            (
                question,
                answer,
                feedback
            )
        )

        conn.commit()

        print(
            "\nFeedback saved successfully."
        )

        return {
            "status": "success",
            "message": "Feedback received successfully.",
            "question": question,
            "feedback": feedback
        }

    except Exception as error:

        if conn:
            conn.rollback()

        print(
            "\nFeedback Database Error:"
        )

        print(
            "Error Type:",
            type(error).__name__
        )

        print(
            "Error:",
            repr(error)
        )

        traceback.print_exc()

        return {
            "status": "error",
            "message": "Unable to save feedback."
        }

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()