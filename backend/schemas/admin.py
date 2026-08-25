from pydantic import BaseModel, Field


# ============================================================
# ADMIN REVIEW ANSWER REQUEST
# ============================================================
#
# Body for PUT /api/admin/reviews/{review_id}, sent as JSON, e.g.:
#     { "answer": "Our office hours are 9am-6pm, Mon-Fri." }
# ============================================================

class ReviewAnswerRequest(BaseModel):

    answer: str = Field(
        ...,
        min_length=1,
        max_length=10000,
        description="Answer written by the admin for this question."
    )
