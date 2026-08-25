from pydantic import BaseModel, Field
from typing import List


# ==========================================
# ASK QUESTION REQUEST
# ==========================================

class QuestionRequest(BaseModel):

    question: str = Field(
        ...,
        min_length=1,
        max_length=500,
        description="Question asked by the user"
    )


# ==========================================
# SOURCE MODEL
# ==========================================

class SourceItem(BaseModel):

    id: int

    similarity: float

    title: str

    source_url: str


# ==========================================
# ASK QUESTION RESPONSE
# ==========================================

class QuestionResponse(BaseModel):

    answer: str

    sources: List[SourceItem] = []

    review_required: bool = False

    status: str


# ==========================================
# FEEDBACK REQUEST
# ==========================================

class FeedbackRequest(BaseModel):

    question: str = Field(
        ...,
        min_length=1,
        max_length=500,
        description="Original user question"
    )

    answer: str = Field(
        default="",
        max_length=10000,
        description="AI answer for the original question"
    )

    feedback: str = Field(
        ...,
        description="User feedback: yes or no"
    )


# ==========================================
# FEEDBACK RESPONSE
# ==========================================

class FeedbackResponse(BaseModel):

    status: str

    message: str

    question: str | None = None

    feedback: str | None = None