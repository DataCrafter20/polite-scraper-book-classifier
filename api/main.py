import os

from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from api.schemas import (
    BookEnrichmentRequest,
    BookEnrichmentResponse,
    BookCategory,
)
from api.llm import (
    classify_book,
    GeminiTimeoutError,
    GeminiServiceError,
    InvalidModelOutputError,
)

load_dotenv()

app = FastAPI(
    title="Book Enrichment API",
    description="AI-powered book classification service.",
    version="1.0.0",
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
):
    # Return HTTP 400 and identify the invalid input field.
    fields = []

    for error in exc.errors():
        location = error.get("loc", ())
        field = str(location[-1]) if location else "request"

        fields.append({
            "field": field,
            "message": error.get("msg", "Invalid input"),
        })

    return JSONResponse(
        status_code=400,
        content={
            "detail": "Invalid request input",
            "fields": fields,
        },
    )


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "Book Enrichment API",
    }


@app.post("/enrich", response_model=BookEnrichmentResponse)
def enrich_book(book: BookEnrichmentRequest):

    # Kill switch: return a deterministic fallback when AI is disabled.
    if os.getenv("LLM_ENABLED", "true").lower() != "true":
        return BookEnrichmentResponse(
            category=BookCategory.UNSURE,
            confidence=0.0,
            reason="AI classification is currently disabled.",
        )

    # Stub mode lets us test without calling Gemini.
    if os.getenv("LLM_STUB", "1") == "1":
        return BookEnrichmentResponse(
            category=BookCategory.UNSURE,
            confidence=0.2,
            reason="Stub mode is active. No AI classification was performed.",
        )

    # Call Gemini when AI is enabled and stub mode is disabled.
    try:
        return classify_book(
            title=book.title,
            description=book.description or "",
        )

    except GeminiTimeoutError:
        return JSONResponse(
            status_code=504,
            content={"detail": "The AI provider request timed out."},
        )

    except InvalidModelOutputError:
        return JSONResponse(
            status_code=422,
            content={"detail": "The AI provider returned an invalid response."},
        )

    except GeminiServiceError:
        return JSONResponse(
            status_code=503,
            content={"detail": "The AI provider is currently unavailable."},
        )

    except Exception:
        return JSONResponse(
            status_code=503,
            content={"detail": "The classification service failed."},
        )
