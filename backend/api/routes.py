from fastapi import APIRouter, HTTPException

from backend.schemas.question import (
    QuestionRequest,
    QuestionResponse,
    FeedbackRequest,
    FeedbackResponse
)

from backend.services.question_service import (
    process_question,
    process_feedback
)


router = APIRouter()


# ============================================================
# ASK QUESTION
# ============================================================

@router.post(
    "/ask",
    response_model=QuestionResponse
)
def ask_question(data: QuestionRequest):

    try:

        result = process_question(
            data.question
        )

        if result.get("status") == "error":

            raise HTTPException(
                status_code=400,
                detail=result.get(
                    "answer",
                    "Invalid question."
                )
            )

        return result

    except HTTPException:
        raise

    except Exception as error:

        print("Question API Error:", error)

        raise HTTPException(
            status_code=500,
            detail="Internal server error."
        )


# ============================================================
# FEEDBACK
# ============================================================

@router.post(
    "/feedback",
    response_model=FeedbackResponse
)
def submit_feedback(data: FeedbackRequest):

    try:

        result = process_feedback(
            question=data.question,
            answer=data.answer,
            feedback=data.feedback
        )

        if result.get("status") == "error":

            raise HTTPException(
                status_code=400,
                detail=result.get(
                    "message",
                    "Invalid feedback."
                )
            )

        return result

    except HTTPException:
        raise

    except Exception as error:

        print("Feedback API Error:", error)

        raise HTTPException(
            status_code=500,
            detail="Internal server error."
        )