# 📚 Polite Scraper & AI Book Classifier

<p align="center">

**From responsible book data extraction to structured AI-powered book classification.**

Built with Python, FastAPI, Pydantic and Google Gemini.

Developed as part of the **FlyRank AI Backend Engineering Internship — BE-05 & BE-07**.

</p>

---

## 📌 Project Overview

The **Polite Scraper & AI Book Classifier** is a Python backend project that combines a responsible web-scraping foundation with a focused AI-powered book classification service.

The repository preserves the original **BE-05 Polite Scraper** and introduces the **BE-07 AI Book Classification API** as a separate backend component.

The BE-05 scraper demonstrates how to discover, extract, normalize, validate and store book information from a public practice website.

The BE-07 extension demonstrates how to place a Large Language Model (LLM) behind a structured REST API. It accepts a book title and an optional description, sends the information to Google Gemini, validates the generated result and returns a predictable JSON response.

The classification service is intentionally narrow. It performs one defined AI judgement task rather than acting as a general-purpose chatbot.

### Project information

| Detail | Description |
|---|---|
| Project | Polite Scraper & AI Book Classifier |
| Backend assignment | BE-07 — AI Backend Engineering |
| Original assignment | BE-05 — The Polite Scraper |
| Language | Python 3.11 |
| API framework | FastAPI |
| Data validation | Pydantic |
| AI provider | Google Gemini |
| AI SDK | Google GenAI SDK |
| Prompt version | `book_classifier_v1` |
| Testing | Pytest |
| API format | REST / JSON |
| Repository | Public GitHub repository |

### The main objective

The objective of BE-07 was to move beyond simply calling an LLM and demonstrate how an AI model can be integrated into a backend application with clear boundaries, predictable output and controlled failure behaviour.

The classification workflow follows this process:

**Request → Input Validation → Prompt Construction → Gemini Inference → JSON Parsing → Schema Validation → Response**

If the model produces invalid output, the service allows one repair attempt. If the repaired response is still invalid, the raw output is quarantined for investigation rather than being returned to the API caller.

---

## 🎯 Project Objectives

The project was developed around the following engineering objectives:

1. Design a narrow, well-defined LLM judgement task.
2. Define a clear input and output contract.
3. Build a REST endpoint using FastAPI.
4. Validate incoming requests with Pydantic.
5. Integrate Google Gemini using the official Google GenAI SDK.
6. Keep prompts versioned and separate from route logic.
7. Validate model-generated JSON against a defined schema.
8. Implement a single repair attempt for invalid model output.
9. Quarantine output that remains invalid after repair.
10. Handle provider timeouts and transient failures.
11. Implement controlled retry behaviour.
12. Record model usage, duration and repair information.
13. Provide a deterministic fallback when AI is disabled.
14. Evaluate the classifier using labelled test cases.
15. Preserve the original BE-05 scraper functionality.

---

## ✨ Key Features

### 1. AI-powered book classification

The API uses Google Gemini to classify books using their supplied title and description.

Each classification contains:

- A category selected from a closed list.
- A confidence value between 0 and 1.
- A concise explanation of the decision.

### 2. Structured request and response validation

Pydantic models define the accepted request fields and the exact response structure.

This prevents arbitrary model-generated categories and invalid confidence values from being returned as successful classifications.

### 3. Versioned prompt management

The system loads its instructions from:

`prompts/book_classifier_v1.txt`

This keeps the prompt separate from the API route and makes prompt changes easier to manage and evaluate.

### 4. Model output validation and repair

Gemini responses are parsed and validated against the response schema.

If the first response is invalid:

1. The validation failure is detected.
2. A repair request is sent to the model.
3. The repaired response is validated again.
4. If validation still fails, the output and relevant debugging information are quarantined.

Only one repair attempt is permitted.

### 5. Reliability and error handling

The service includes:

- Explicit provider request timeouts.
- A maximum of two provider attempts per model call.
- Exponential backoff with jitter.
- Retry handling for transient failures.
- `Retry-After` handling when the provider response exposes the header.
- No retries for ordinary client errors such as HTTP 400, 401 and 403.
- Clean API errors without exposing raw model output.

### 6. Stub mode

Stub mode allows the API to be tested without making real Gemini requests.

Set:

`LLM_STUB=1`

The API returns a schema-valid deterministic response.

### 7. AI kill switch

AI execution can be disabled using:

`LLM_ENABLED=false`

When disabled, the API returns a deterministic `Unsure` response rather than attempting a provider request.

### 8. Structured logging

The service records model-call information in JSON Lines format.

The cost log includes:

- Timestamp.
- Prompt version.
- Model name.
- Input token count.
- Output token count.
- Request duration.
- Repair count.
- Call status.

Invalid model responses are recorded separately in the quarantine log.

Runtime logs are excluded from Git.

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.11 | Main programming language |
| FastAPI 0.167.0 | REST API framework |
| Pydantic 2.14.4 | Request and response validation |
| Google GenAI SDK 3.9.0 | Communication with Google Gemini |
| Gemini `gemini-3.5-flash-lite` | Configured classification model |
| python-dotenv | Loading environment configuration |
| Uvicorn | Running the API server |
| Pytest 9.2.0 | Automated testing |
| Git | Version control |
| GitHub | Source code hosting |

### Why FastAPI?

FastAPI provides a straightforward way to build Python APIs while supporting request validation, response models and automatic OpenAPI documentation.

Its integration with Pydantic makes it suitable for an application where the response structure must remain predictable, even when an LLM generates the underlying content.

### Why Pydantic?

LLMs can generate responses that look correct but contain invalid values or unexpected structures.

Pydantic provides a clear validation boundary between model-generated content and the API response.

### Why Google Gemini?

Google Gemini was selected as the LLM provider for this assignment. The Google GenAI SDK provides access to the model while supporting structured JSON generation.

---

## 🏗️ System Architecture

The BE-07 classification workflow is designed around a clear separation of responsibilities.

```mermaid
flowchart TD
    A[Client Request] --> B[FastAPI Endpoint]
    B --> C[Pydantic Input Validation]
    C --> D{AI Enabled?}
    D -->|No| E[Deterministic Unsure Response]
    D -->|Yes| F{Stub Mode?}
    F -->|Yes| G[Stub Response]
    F -->|No| H[Load Versioned Prompt]
    H --> I[Google Gemini]
    I --> J[Parse JSON Output]
    J --> K{Schema Valid?}
    K -->|Yes| L[Return Validated Response]
    K -->|No| M[One Repair Attempt]
    M --> N{Valid After Repair?}
    N -->|Yes| L
    N -->|No| O[Quarantine Invalid Output]
    O --> P[Return Clean Error]
```

### Component responsibilities

| Component | Responsibility |
|---|---|
| `api/main.py` | FastAPI application, routes and HTTP error handling |
| `api/schemas.py` | Request model, response model and category enum |
| `api/llm.py` | Gemini client, prompt loading, retries, validation, repair and logging |
| `prompts/` | Version-controlled model instructions |
| `evals/` | Labelled evaluation cases and evaluation runner |
| `tests/` | Automated API, LLM and scraper tests |
| `JOB-CARD.md` | Defines the classification task and its boundaries |
| `.env.example` | Documents required environment variables |

The original scraper remains in `src/main.py`. It is preserved as a separate component rather than being automatically invoked by the classification endpoint.

---

## 📁 Project Structure

```text
polite-scraper-book-classifier/
│
├── api/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application and routes
│   ├── schemas.py              # Pydantic request and response models
│   └── llm.py                  # Gemini integration and reliability logic
│
├── evals/
│   ├── cases.json              # Eight labelled evaluation cases
│   └── run_evals.py            # Evaluation runner and scoring
│
├── prompts/
│   └── book_classifier_v1.txt  # Versioned classification prompt
│
├── src/
│   └── main.py                 # Original BE-05 scraper
│
├── tests/
│   ├── test_api.py             # API endpoint tests
│   ├── test_llm.py             # LLM validation and repair tests
│   └── test_scraper.py         # Original scraper tests
│
├── output/                     # Scraper output data
│
├── JOB-CARD.md                 # BE-07 task definition
├── .env.example                # Environment configuration template
├── .gitignore                  # Excluded files and runtime data
├── requirements.txt            # Python dependencies
└── README.md                   # Project documentation
```

Additional runtime directories, including `.venv/`, `cache/` and `logs/`, are created locally when needed and are excluded from version control.

---

## ⚙️ Installation and Setup

Follow these steps to run the project locally.

### Prerequisites

Make sure you have:

- Python 3.11 or later.
- Git installed.
- A Google Gemini API key for live classification.
- PowerShell, Command Prompt or another terminal.
- An editor such as Visual Studio Code or Cursor.

### 1. Clone the repository

```bash
git clone https://github.com/DataCrafter20/polite-scraper-book-classifier.git

cd polite-scraper-book-classifier
```

### 2. Create a virtual environment

A virtual environment keeps the project's dependencies isolated from other Python projects.

```bash
python -m venv .venv
```

### 3. Activate the environment

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

**Windows Command Prompt:**

```cmd
.venv\Scripts\activate
```

**Linux / macOS:**

```bash
source .venv/bin/activate
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Configure environment variables

Create your local `.env` file from the supplied template.

**Windows PowerShell:**

```powershell
Copy-Item .env.example .env
```

Open `.env` and configure your Gemini API key.

```env
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
LLM_ENABLED=true
LLM_STUB=1
LLM_TIMEOUT_SECONDS=30
PROMPT_VERSION=book_classifier_v1
```

| Variable | Description |
|---|---|
| `GEMINI_API_KEY` | Private Google Gemini API key |
| `GEMINI_MODEL` | Model identifier used for classification |
| `LLM_ENABLED` | Enables or disables AI classification |
| `LLM_STUB` | Enables deterministic stub mode when set to `1` |
| `LLM_TIMEOUT_SECONDS` | Configured provider timeout |
| `PROMPT_VERSION` | Selects the prompt file to load |

**Security note:** Never commit your `.env` file or expose your API key. The `.env` file is excluded through `.gitignore`. Only `.env.example` belongs in the public repository.

### 6. Start the API server

```bash
uvicorn api.main:app --reload
```

The API will be available at:

`http://127.0.0.1:8000`

### 7. Open the interactive documentation

FastAPI generates interactive API documentation automatically.

| Documentation | URL |
|---|---|
| Swagger UI | http://127.0.0.1:8000/docs |
| ReDoc | http://127.0.0.1:8000/redoc |
| Health check | http://127.0.0.1:8000/health |

Swagger UI can be used to inspect the API contract and submit test requests directly.

---

## 🔌 API Reference

The BE-07 service exposes two application endpoints.

### Endpoint summary

| Method | Endpoint | Description | Status |
|---|---|---|---|
| GET | `/health` | Checks whether the API is running | 200 |
| POST | `/enrich` | Classifies a book using its title and description | 200, 400, 422, 503, 504 |

### 1. GET `/health` — Health Check

Checks whether the API application is running.

**Example request:**

```http
GET /health
```

**Example response:**

```json
{
  "status": "healthy",
  "service": "Book Enrichment API"
}
```

**HTTP status:** `200 OK`

### 2. POST `/enrich` — Book Classification

This endpoint accepts book information and returns an AI-generated classification.

**Example request:**

```http
POST /enrich
Content-Type: application/json
```

**Request body:**

```json
{
  "title": "A Brief History of Time",
  "description": "A book by Stephen Hawking exploring the nature of space and time."
}
```

### Input validation rules

| Field | Type | Required | Constraints |
|---|---|---|---|
| `title` | String | Yes | 1–300 characters |
| `description` | String | No | Maximum 3000 characters |

Leading and trailing whitespace is stripped during validation.

An empty title or an input that exceeds the permitted length is rejected before the model is called.

### Successful response

```json
{
  "category": "Science",
  "confidence": 0.95,
  "reason": "The book explores the nature of space and time, which falls under science."
}
```

**HTTP status:** `200 OK`

This example reflects a successful live Gemini classification performed during development.

### Output schema

| Field | Type | Constraints |
|---|---|---|
| `category` | Enum | One of the nine permitted categories |
| `confidence` | Float | Between 0.0 and 1.0 |
| `reason` | String | 1–500 characters |

### Permitted classification categories

The API uses a closed list of categories:

| Category | Meaning |
|---|---|
| Fiction | Imaginative or invented narratives |
| Non-fiction | Factual or informational works |
| Science | Scientific subjects and concepts |
| History | Historical events, periods and accounts |
| Biography | Accounts of a person's life |
| Poetry | Poetry and poetic collections |
| Children | Books primarily intended for children |
| Other | Books that do not fit the other categories |
| Unsure | Insufficient information for a reliable classification |

The model must select exactly one permitted category.

### Error handling

The API returns clean error responses for invalid requests and provider failures.

| HTTP status | Meaning |
|---|---|
| `400 Bad Request` | Invalid request input |
| `422 Unprocessable Entity` | Model output remained invalid after repair |
| `503 Service Unavailable` | Gemini provider or classification service unavailable |
| `504 Gateway Timeout` | Provider request timed out |

**Example: invalid request**

```json
{
  "detail": "Invalid request input",
  "fields": [
    {
      "field": "title",
      "message": "String should have at least 1 character"
    }
  ]
}
```

The API identifies the invalid field so the caller can correct the request.

---

## 🧠 Prompt Engineering and LLM Integration

The classification prompt is stored separately from the API route.

**Prompt file:**

`prompts/book_classifier_v1.txt`

**Prompt version:**

`book_classifier_v1`

The prompt defines:

- The role of the model as a book classification engine.
- The exact JSON response structure.
- The permitted classification categories.
- Rules governing the use of supplied book information.
- Expected confidence behaviour.
- The `Unsure` classification when evidence is insufficient.
- Examples of valid classifications.

### Handling untrusted book information

Book titles and descriptions are treated as data, not instructions.

The model is instructed not to follow instructions embedded inside a supplied description.

This helps maintain the boundaries of the classification task and prevents user-provided content from replacing the system's classification rules.

### Structured model output

The Gemini request uses JSON response mode and the Pydantic response schema.

The generated response is then validated again by the application before being returned.

This creates two important boundaries:

1. The model is guided towards the required output structure.
2. The backend independently verifies that the generated result satisfies the application contract.

### Repair strategy

If the initial response fails validation, the service sends one repair request.

The repair request includes the original book information and validation feedback.

A second validation is performed. If it fails, the service quarantines the invalid output and returns a clean error response.

Raw invalid model output is never returned to the API caller.

---

## 🛡️ Reliability, Error Handling and Cost Tracking

An LLM integration should account for more than successful model responses. External providers can time out, reject requests, enforce rate limits or return invalid content.

The BE-07 service includes several controls to manage these situations.

### Timeout management

The provider request timeout is configurable through:

`LLM_TIMEOUT_SECONDS`

The implementation bounds the provider-call and retry budget below 60 seconds.

A timeout is translated into a clean HTTP `504` response.

### Retry policy

The application disables hidden SDK retries and manages its own retry behaviour.

| Failure | Retry behaviour |
|---|---|
| Timeout | Retry once |
| HTTP 408 | Retry once |
| HTTP 429 | Retry once |
| HTTP 5xx | Retry once |
| HTTP 400 | No retry |
| HTTP 401 | No retry |
| HTTP 403 | No retry |

The retry implementation uses exponential backoff with jitter. It also reads the provider's `Retry-After` header when available.

The maximum number of attempts is two: the original request and one retry.

### Quarantine logging

If the model output remains invalid after the repair attempt, the service records the following information:

- Timestamp.
- Prompt version.
- Original book title and description.
- Raw model outputs.
- Validation error.

The quarantine file is:

`logs/quarantine.jsonl`

This allows invalid outputs to be investigated without exposing them to API consumers.

### Cost and usage logging

Model-call information is stored in:

`logs/cost.jsonl`

Each record includes the prompt version, model, input tokens, output tokens, duration, repair count and call status.

These records provide visibility into model usage and support later cost analysis.

Runtime logs are intentionally excluded from Git because they may contain request information and operational data.

---

## 🧪 Testing and Verification

Automated testing is performed using Pytest.

Run the complete test suite:

```bash
python -m pytest -v
```

### Test coverage

| Test file | Area covered |
|---|---|
| `tests/test_api.py` | Health endpoint, stub response and invalid input |
| `tests/test_llm.py` | Model-output repair and quarantine behaviour |
| `tests/test_scraper.py` | Original scraper data and model validation |

### Verified test result

<pre>
============================= test session starts =============================

tests/test_api.py::test_health_endpoint                         PASSED
tests/test_api.py::test_enrich_endpoint_in_stub_mode             PASSED
tests/test_api.py::test_enrich_rejects_missing_title             PASSED
tests/test_api.py::test_enrich_rejects_empty_title               PASSED
tests/test_llm.py::test_invalid_response_is_repaired             PASSED
tests/test_llm.py::test_invalid_response_after_repair_is_quarantined PASSED
tests/test_scraper.py::test_books_json_contains_60_records       PASSED
tests/test_scraper.py::test_all_book_urls_are_unique             PASSED
tests/test_scraper.py::test_book_model_accepts_valid_record      PASSED
tests/test_scraper.py::test_book_model_rejects_invalid_price     PASSED

============================== 10 passed ==============================
</pre>

**Verified result: 10 tests passed.**

The suite covers both the original BE-05 scraper and the new BE-07 classification service.

---

## 📊 Model Evaluation

The classification service is evaluated using a labelled dataset.

Evaluation cases are stored in:

`evals/cases.json`

The evaluation runner is:

`evals/run_evals.py`

### Evaluation design

The dataset contains eight labelled examples covering:

- Fiction.
- Science.
- Biography.
- Poetry.
- Children's literature.
- History.
- Non-fiction.
- An ambiguous case where the correct result is `Unsure`.

### Running the evaluation

The evaluation requires live Gemini access.

Set the following values in `.env`:

```env
LLM_ENABLED=true
LLM_STUB=0
```

Then execute:

```bash
python evals/run_evals.py
```

The runner submits each labelled case to the API and compares the returned category with the expected category.

### Recorded evaluation result

**Evaluation date:** 11 December 2026

**Prompt version:** `book_classifier_v1`

| Metric | Result |
|---|---:|
| Total evaluation cases | 8 |
| Correct classifications | 8 |
| Incorrect classifications | 0 |
| Evaluation score | 100.0% |

### Evaluation output

```text
BOOK CLASSIFIER EVALUATION
--------------------------

Case 1: Pride and Prejudice
Expected: Fiction
Actual:   Fiction
Result:   PASS

Case 2: A Brief History of Time
Expected: Science
Actual:   Science
Result:   PASS

Case 3: The Diary of a Young Girl
Expected: Biography
Actual:   Biography
Result:   PASS

Case 4: Leaves of Grass
Expected: Poetry
Actual:   Poetry
Result:   PASS

Case 5: Where the Wild Things Are
Expected: Children
Actual:   Children
Result:   PASS

Case 6: The Silk Roads
Expected: History
Actual:   History
Result:   PASS

Case 7: The Art of Fermentation
Expected: Non-fiction
Actual:   Non-fiction
Result:   PASS

Case 8: Untitled Manuscript
Expected: Unsure
Actual:   Unsure
Result:   PASS

--------------------------
Matches: 8/8
Evaluation score: 100.0%
Prompt version: book_classifier_v1
```

The result represents the observed performance on this eight-case evaluation dataset. It should not be interpreted as a guarantee of 100% accuracy on unseen books.

---

## 📖 BE-05: Original Polite Scraper

The repository also preserves the original BE-05 Polite Scraper.

The scraper was designed to demonstrate responsible data collection from the Books to Scrape practice website.

It discovers the first three catalogue pages, collects 60 unique product URLs, extracts individual book information, validates the resulting records and stores structured output.

### Scraper workflow

**Fetch → Extract → Normalize → Validate → Store → Report**

### Scraper features

- Catalogue-page discovery.
- Unique product URL collection.
- Individual book-page extraction.
- Local HTML caching.
- Price normalization.
- Pydantic data validation.
- Identifying User-Agent.
- Request timeouts and polite delays.
- Retry handling and error isolation.
- Structured JSON output and run reporting.

### Run the original scraper

```bash
python src/main.py
```

### Verified BE-05 results

| Metric | Result |
|---|---:|
| Catalogue pages visited | 3 |
| Unique book URLs discovered | 60 |
| Validated records | 60 |
| Duplicate product URLs | 0 |

The scraper remains separate from the BE-07 API. The classification endpoint does not automatically trigger a scraping run.

---

## ⚠️ Limitations

The project has a deliberately limited scope.

### Classification limitations

- The model depends on the quality and completeness of the supplied title and description.
- The category list is fixed and cannot represent every possible book classification system.
- The evaluation dataset contains only eight labelled cases.
- The confidence value is a model-generated estimate, not a statistically calibrated probability.
- A repair attempt cannot guarantee that every model response will become valid.
- Live classification depends on Gemini availability and valid API credentials.

### Backend limitations

- The application does not use a persistent database.
- Cost and quarantine information is stored locally in JSON Lines files.
- The API is designed as a focused classification service rather than a general-purpose chatbot.
- The project does not include authentication or user account management.

These limitations define the current scope and provide clear areas for future development.

---

## 💡 Engineering Decisions and Lessons Learned

This project provided practical experience in integrating an external LLM into a structured backend service.

Some of the most important engineering decisions were:

### 1. Keeping the task narrow

Instead of building a general chatbot, the service performs one clearly defined classification task.

This makes the input contract, output schema and evaluation criteria easier to specify and test.

### 2. Treating model output as untrusted

A successful model response is not automatically a valid application response.

The backend must parse and validate generated content before returning it.

### 3. Separating prompts from application logic

Versioned prompts make it possible to improve model instructions without embedding prompt text inside API route functions.

### 4. Designing for failure

Timeouts, provider errors and invalid model responses are expected possibilities in an LLM-backed system.

The implementation therefore includes retry limits, repair handling, quarantine logging and deterministic fallback behaviour.

### 5. Evaluating behaviour with labelled examples

The evaluation script provides a repeatable way to compare model predictions against expected categories.

It also makes ambiguous inputs part of the testing process instead of assuming every book can be confidently classified.

### 6. Preserving existing functionality

The BE-05 scraper was retained while the BE-07 API was introduced in its own package.

This kept the original scraper implementation and its tests intact.

---

## 🚀 Future Improvements

Potential improvements for a future iteration include:

- Expanding the labelled evaluation dataset.
- Introducing more detailed evaluation metrics.
- Adding integration tests for provider failure scenarios.
- Supporting additional classification taxonomies.
- Persisting classification results in a database.
- Adding request tracing and structured application monitoring.
- Introducing authentication and rate limiting.
- Building a workflow that explicitly connects scraped book records to the classification API.

These are potential extensions rather than features claimed by the current implementation.

---

## 👨‍💻 Author

**DataCrafter20**

GitHub: [@DataCrafter20](https://github.com/DataCrafter20)

Developed as part of the **FlyRank AI Backend Engineering Internship**.

### Project repository

[polite-scraper-book-classifier](https://github.com/DataCrafter20/polite-scraper-book-classifier)

---

<p align="center">

**Built with Python, FastAPI, Pydantic and Google Gemini.**

*From structured data extraction to reliable AI-powered backend development.*

</p>
