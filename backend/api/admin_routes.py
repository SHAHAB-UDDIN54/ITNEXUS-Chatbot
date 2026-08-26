# ============================================================
# INTEXUS - ADMIN API ROUTES
# ============================================================

import logging

from fastapi import APIRouter, HTTPException

from backend.schemas.admin import ReviewAnswerRequest
from database.connection import get_db_connection
from database.vector_store import store_embedding
from ingestion.embedding import create_embedding


logger = logging.getLogger(__name__)


# ============================================================
# ROUTER
# ============================================================

router = APIRouter(
    prefix="/api/admin",
    tags=["Admin"]
)


# ============================================================
# ADD ADMIN ANSWER TO KNOWLEDGE BASE
# ============================================================

def add_answer_to_knowledge_base(
    question: str,
    answer: str,
    review_id: int
) -> bool:
    """
    Store an admin-approved question/answer pair
    in the vector knowledge base.
    """

    try:

        question = str(question).strip()
        answer = str(answer).strip()

        if not question or not answer:

            logger.warning(
                "Cannot add empty admin answer to knowledge base."
            )

            return False

        # ----------------------------------------------------
        # Question + Answer
        # ----------------------------------------------------

        content = (
            f"Question: {question}\n"
            f"Answer: {answer}"
        )

        # ----------------------------------------------------
        # Create embedding
        # ----------------------------------------------------

        embedding = create_embedding(content)

        # ----------------------------------------------------
        # Store in vector database
        # ----------------------------------------------------

        store_embedding(
            content=content,
            embedding=embedding,
            metadata={
                "title": "Admin Answer",
                "source_url": "",
                "content_type": "admin_answer",
                "review_id": review_id
            }
        )

        logger.info(
            "Admin answer for review #%s added to knowledge base.",
            review_id
        )

        return True

    except Exception:

        logger.exception(
            "Failed to add review #%s answer to knowledge base.",
            review_id
        )

        return False


# ============================================================
# ADMIN STATS
# ============================================================

@router.get("/stats")
def get_admin_stats():
    """
    Return dashboard statistics.
    """

    conn = None
    cursor = None

    try:

        conn = get_db_connection()
        cursor = conn.cursor()

        # ----------------------------------------------------
        # Total feedback
        # ----------------------------------------------------

        cursor.execute(
            """
            SELECT COUNT(*)
            FROM feedback;
            """
        )

        total_feedback = cursor.fetchone()[0]

        # ----------------------------------------------------
        # Positive feedback
        # ----------------------------------------------------

        cursor.execute(
            """
            SELECT COUNT(*)
            FROM feedback
            WHERE feedback = 'yes';
            """
        )

        positive_feedback = cursor.fetchone()[0]

        # ----------------------------------------------------
        # Negative feedback
        # ----------------------------------------------------

        cursor.execute(
            """
            SELECT COUNT(*)
            FROM feedback
            WHERE feedback = 'no';
            """
        )

        negative_feedback = cursor.fetchone()[0]

        # ----------------------------------------------------
        # Pending reviews
        # ----------------------------------------------------

        cursor.execute(
            """
            SELECT COUNT(*)
            FROM review_questions
            WHERE status = 'pending';
            """
        )

        pending_reviews = cursor.fetchone()[0]

        # ----------------------------------------------------
        # Reviewed questions
        # ----------------------------------------------------

        cursor.execute(
            """
            SELECT COUNT(*)
            FROM review_questions
            WHERE status = 'reviewed';
            """
        )

        reviewed_questions = cursor.fetchone()[0]

        return {
            "status": "success",
            "total_feedback": total_feedback,
            "positive_feedback": positive_feedback,
            "negative_feedback": negative_feedback,
            "pending_reviews": pending_reviews,
            "reviewed_questions": reviewed_questions
        }

    except Exception:

        logger.exception(
            "Admin stats error."
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to load admin statistics."
        )

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()


# ============================================================
# GET ALL FEEDBACK
# ============================================================

@router.get("/feedback")
def get_feedback():
    """
    Return all user feedback.
    """

    conn = None
    cursor = None

    try:

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT
                id,
                question,
                answer,
                feedback,
                created_at
            FROM feedback
            ORDER BY id DESC;
            """
        )

        rows = cursor.fetchall()

        feedback_list = [
            {
                "id": row[0],
                "question": row[1],
                "answer": row[2],
                "feedback": row[3],
                "created_at": row[4]
            }
            for row in rows
        ]

        return {
            "status": "success",
            "count": len(feedback_list),
            "feedback": feedback_list
        }

    except Exception:

        logger.exception(
            "Admin feedback error."
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to load feedback."
        )

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()


# ============================================================
# DELETE FEEDBACK
# ============================================================

@router.delete("/feedback/{feedback_id}")
def delete_feedback(feedback_id: int):
    """
    Permanently delete one feedback record.

    Example:
        DELETE /api/admin/feedback/15
    """

    conn = None
    cursor = None

    try:

        conn = get_db_connection()
        cursor = conn.cursor()

        # ----------------------------------------------------
        # Delete feedback
        # ----------------------------------------------------

        cursor.execute(
            """
            DELETE FROM feedback
            WHERE id = %s
            RETURNING id;
            """,
            (feedback_id,)
        )

        deleted_row = cursor.fetchone()

        # ----------------------------------------------------
        # Feedback not found
        # ----------------------------------------------------

        if not deleted_row:

            conn.rollback()

            raise HTTPException(
                status_code=404,
                detail="Feedback not found."
            )

        # ----------------------------------------------------
        # Commit
        # ----------------------------------------------------

        conn.commit()

        logger.info(
            "Feedback #%s deleted successfully.",
            feedback_id
        )

        return {
            "status": "success",
            "message": "Feedback deleted successfully.",
            "deleted_id": deleted_row[0]
        }

    except HTTPException:

        raise

    except Exception:

        if conn:
            conn.rollback()

        logger.exception(
            "Failed to delete feedback #%s.",
            feedback_id
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to delete feedback."
        )

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()


# ============================================================
# GET ALL REVIEW QUESTIONS
# ============================================================

@router.get("/reviews")
def get_review_questions():
    """
    Return all questions submitted for admin review.
    """

    conn = None
    cursor = None

    try:

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT
                id,
                question,
                answer,
                status,
                created_at,
                reviewed_at
            FROM review_questions
            ORDER BY id DESC;
            """
        )

        rows = cursor.fetchall()

        reviews = [
            {
                "id": row[0],
                "question": row[1],
                "answer": row[2],
                "status": row[3],
                "created_at": row[4],
                "reviewed_at": row[5]
            }
            for row in rows
        ]

        return {
            "status": "success",
            "count": len(reviews),
            "reviews": reviews
        }

    except Exception:

        logger.exception(
            "Admin reviews error."
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to load review questions."
        )

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()


# ============================================================
# DELETE REVIEW QUESTION
# ============================================================

@router.delete("/reviews/{review_id}")
def delete_review_question(review_id: int):
    """
    Permanently delete one review question.

    This works for BOTH:

        pending questions
        reviewed questions

    Example:
        DELETE /api/admin/reviews/10
    """

    conn = None
    cursor = None

    try:

        conn = get_db_connection()
        cursor = conn.cursor()

        # ----------------------------------------------------
        # Delete review question
        # ----------------------------------------------------

        cursor.execute(
            """
            DELETE FROM review_questions
            WHERE id = %s
            RETURNING id, question, status;
            """,
            (review_id,)
        )

        deleted_row = cursor.fetchone()

        # ----------------------------------------------------
        # Review question not found
        # ----------------------------------------------------

        if not deleted_row:

            conn.rollback()

            raise HTTPException(
                status_code=404,
                detail="Review question not found."
            )

        # ----------------------------------------------------
        # Commit deletion
        # ----------------------------------------------------

        conn.commit()

        logger.info(
            "Review question #%s deleted successfully.",
            review_id
        )

        return {
            "status": "success",
            "message": "Review question deleted successfully.",
            "deleted_id": deleted_row[0],
            "question": deleted_row[1],
            "previous_status": deleted_row[2]
        }

    except HTTPException:

        raise

    except Exception:

        if conn:
            conn.rollback()

        logger.exception(
            "Failed to delete review question #%s.",
            review_id
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to delete review question."
        )

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()


# ============================================================
# ANSWER / REVIEW QUESTION
# ============================================================

@router.put("/reviews/{review_id}")
def review_question(
    review_id: int,
    payload: ReviewAnswerRequest
):
    """
    Admin answers a review question.

    Process:

        1. Validate answer.
        2. Update review_questions.
        3. Mark question as reviewed.
        4. Save reviewed time.
        5. Add Q&A to vector knowledge base.
    """

    answer = (
        str(payload.answer).strip()
        if payload.answer is not None
        else ""
    )

    # --------------------------------------------------------
    # Validate answer
    # --------------------------------------------------------

    if not answer:

        raise HTTPException(
            status_code=400,
            detail="Answer cannot be empty."
        )

    conn = None
    cursor = None

    try:

        conn = get_db_connection()
        cursor = conn.cursor()

        # ----------------------------------------------------
        # Update review
        # ----------------------------------------------------

        cursor.execute(
            """
            UPDATE review_questions
            SET
                answer = %s,
                status = 'reviewed',
                reviewed_at = CURRENT_TIMESTAMP
            WHERE id = %s
            RETURNING
                id,
                question,
                answer,
                status,
                created_at,
                reviewed_at;
            """,
            (
                answer,
                review_id
            )
        )

        row = cursor.fetchone()

        # ----------------------------------------------------
        # Review not found
        # ----------------------------------------------------

        if not row:

            conn.rollback()

            raise HTTPException(
                status_code=404,
                detail="Review question not found."
            )

        # ----------------------------------------------------
        # Commit database update
        # ----------------------------------------------------

        conn.commit()

        question = row[1]

        # ----------------------------------------------------
        # Add answer to vector knowledge base
        # ----------------------------------------------------

        added_to_kb = add_answer_to_knowledge_base(
            question=question,
            answer=answer,
            review_id=review_id
        )

        # ----------------------------------------------------
        # Response message
        # ----------------------------------------------------

        if added_to_kb:

            message = (
                "Review question answered and "
                "knowledge base updated."
            )

        else:

            message = (
                "Review question answered, but the "
                "knowledge base update failed. "
                "Check server logs."
            )

        return {
            "status": "success",
            "message": message,
            "added_to_knowledge_base": added_to_kb,
            "review": {
                "id": row[0],
                "question": row[1],
                "answer": row[2],
                "status": row[3],
                "created_at": row[4],
                "reviewed_at": row[5]
            }
        }

    except HTTPException:

        raise

    except Exception:

        if conn:
            conn.rollback()

        logger.exception(
            "Review question #%s error.",
            review_id
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to review question."
        )

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()