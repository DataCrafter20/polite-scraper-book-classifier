from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


class BookCategory(str, Enum):
    FICTION = "Fiction"
    NON_FICTION = "Non-fiction"
    SCIENCE = "Science"
    HISTORY = "History"
    BIOGRAPHY = "Biography"
    POETRY = "Poetry"
    CHILDREN = "Children"
    OTHER = "Other"
    UNSURE = "Unsure"


class BookEnrichmentRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(
        min_length=1,
        max_length=300,
        description="The title of the book."
    )

    description: Optional[str] = Field(
        default=None,
        max_length=3000,
        description="A short description of the book."
    )


class BookEnrichmentResponse(BaseModel):
    category: BookCategory

    confidence: float = Field(
        ge=0.0,
        le=1.0,
        description="Confidence score between 0 and 1."
    )

    reason: str = Field(
        min_length=1,
        max_length=500,
        description="A short explanation for the classification."
    )
