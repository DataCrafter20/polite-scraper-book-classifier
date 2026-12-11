# 📚 Polite Scraper — Books to Scrape

**A lightweight, responsible web scraper built with Python, Requests, Beautiful Soup and Pydantic.**

A practical web-scraping project that discovers, extracts, cleans, validates and stores book information from a public scraping practice website.

The scraper navigates three catalogue pages, discovers 60 unique books, visits their individual product pages and produces structured JSON output. It also implements local HTML caching, polite request handling, validation and error reporting to make the scraping process more reliable and repeatable.

---

## 🎯 Project Overview

| Detail | Description |
|---|---|
| Project | Polite Scraper |
| Assignment | BE-05 — The Polite Scraper |
| Target | [Books to Scrape](https://books.toscrape.com/) |
| Language | Python 3 |
| Scraping | Requests + Beautiful Soup |
| Validation | Pydantic |
| Data storage | JSON |
| Scope | First 3 catalogue pages |
| Expected records | 60 unique books |

### Project objective

The goal is to build a scraper that does more than simply download website content.

It should demonstrate a complete data collection pipeline:

**Fetch → Extract → Normalize → Validate → Store → Report**

Each stage has a specific responsibility, helping ensure that the collected information is consistent, traceable and usable.

---

## ✨ Features

- **Catalogue discovery:** Automatically navigates the first three catalogue pages using the website's Next link.
- **Unique URL collection:** Identifies and stores 60 unique book product URLs without duplicates.
- **Individual product scraping:** Visits each book's product page and extracts its information.
- **HTML caching:** Saves downloaded pages locally to avoid unnecessary repeat requests.
- **Data normalization:** Converts price strings into numeric GBP values while preserving the original price text.
- **Data validation:** Uses Pydantic to validate extracted book records before saving them.
- **Polite request handling:** Uses an identifying User-Agent, request timeouts and a minimum 500-millisecond delay before real requests.
- **Retry handling:** Retries timeouts and server errors once, while avoiding retries for HTTP errors such as 403 and 404.
- **Error isolation:** Records individual page failures without stopping the entire scraping process.
- **Structured output:** Saves validated records, errors and execution statistics as JSON files.
- **Repeatable execution:** Reuses cached HTML when the scraper is run again.

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Requests | Sending HTTP requests |
| Beautiful Soup 4 | Parsing and extracting HTML content |
| Pydantic | Validating extracted records |
| JSON | Storing structured data |
| hashlib | Generating unique cache filenames |
| pathlib | Managing project files and directories |
| argparse | Supporting command-line options |

---

## 📂 Project Structure

```text
polite-scraper/
│
├── src/
│   └── main.py
│
├── cache/
│   ├── catalogue-page-1.html
│   ├── catalogue-page-2.html
│   ├── catalogue-page-3.html
│   └── books/
│       └── book-*.html
│
├── output/
│   ├── books.json
│   ├── errors.json
│   └── run-report.json
│
├── .gitignore
├── README.md
└── requirements.txt
```

**Directory descriptions:**

- `src/` — Contains the scraper implementation.
- `cache/` — Stores downloaded catalogue and individual product HTML pages locally.
- `output/` — Contains validated book records, error information and execution reports.
- `requirements.txt` — Lists the Python dependencies needed to run the project.
- `.gitignore` — Prevents virtual environments, cached HTML and unnecessary files from being committed.

---

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/DataCrafter20/polite-scraper.git

cd polite-scraper
```

### 2. Create a virtual environment

```bash
python -m venv ps
```

Activate it on Windows PowerShell:

```powershell
.\ps\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the scraper

```bash
python src/main.py
```

The scraper will discover the first three catalogue pages, collect the book URLs, retrieve the individual product pages and save the resulting records.

---

## 🔄 How the Scraper Works

### 1. Fetch

The scraper sends HTTP requests to the catalogue and product pages using an identifying User-Agent and a request timeout.

Downloaded HTML is saved locally so that subsequent runs can reuse the cached pages.

### 2. Extract

Beautiful Soup parses the HTML and extracts the required book information from each product page.

### 3. Normalize

Prices are cleaned and converted from text into numeric GBP values.

For example:

```text
Original price: £51.77
Numeric price: 51.77
```

The original price text is retained alongside the normalized value.

### 4. Validate

Each extracted record is checked against a Pydantic model.

The validation rules include:

- A non-empty book title.
- A product URL represented as a string.
- A positive numeric price.
- Required availability and rating information.
- A valid source catalogue page number.
- A fetch timestamp.

Descriptions are optional because they may not always be available.

### 5. Store

Valid records are written to `output/books.json`.

Invalid records and failed pages are recorded separately in `output/errors.json`.

### 6. Report

At the end of execution, the scraper generates `output/run-report.json`, containing information about the scraping process, including execution duration, pages fetched, cache hits, valid records, invalid records and failed pages.

---

## 📊 Data Schema

Each validated book record contains the following fields:

| Field | Description | Example |
|---|---|---|
| `title` | Book title | A Light in the Attic |
| `product_url` | Individual product URL | Product page address |
| `price_text` | Original price string | £51.77 |
| `price_gbp` | Numeric GBP price | 51.77 |
| `availability_text` | Availability information | In stock |
| `rating_text` | Star rating | Three |
| `description` | Book description, if available | Optional text |
| `source_page` | Catalogue page where the book was discovered | 1 |
| `fetched_at` | UTC timestamp of extraction | ISO 8601 timestamp |

---

## 🧪 Testing and Verification

The scraper was tested against the first three catalogue pages and all 60 discovered product URLs.

### Normal execution

```powershell
python src/main.py
```

Verified results:

| Metric | Result |
|---|---:|
| Catalogue pages visited | 3 |
| Unique book URLs discovered | 60 |
| Detail pages fetched | 60 |
| Valid records | 60 |
| Invalid records | 0 |
| Failed pages | 0 |

### Cache verification

The scraper was executed again after the initial download.

The second execution successfully loaded the cached catalogue and product pages rather than downloading them again.

This demonstrates that the caching mechanism reduces unnecessary HTTP requests.

### Broken-page handling

The scraper also supports a deliberate failure test:

```powershell
python src/main.py --test-broken-page
```

This adds a deliberately invalid product URL to the scraping process.

Verified behaviour:

- All 60 valid book records are preserved.
- The invalid product page is detected.
- The failure is recorded in `errors.json`.
- The scraper completes without crashing.

**Note:** The broken-page test replaces the existing output files with the test run's results. Run `python src/main.py` again afterwards to restore the normal 60-record output.

### JSON verification

The generated output was checked to confirm that:

- Exactly 60 records were saved.
- All 60 product URLs were unique.
- The first extracted book was *A Light in the Attic*.

---

## 🤝 Responsible Scraping

This project uses [Books to Scrape](https://books.toscrape.com/), a fictional bookstore made available by ToScrape as a practice environment for learning web scraping.

The project deliberately limits collection to the first three catalogue pages rather than scraping the entire website.

### Responsible scraping practices

- An identifying User-Agent is included with requests.
- Requests use a 10-second timeout.
- A minimum delay of 500 milliseconds is applied before real HTTP requests.
- Downloaded HTML is cached to reduce repeated requests.
- Only the information required for the assignment is collected.
- Failed requests are handled without repeatedly hammering the website.

### Robots.txt check

The following URL was checked:

https://books.toscrape.com/robots.txt

It returned HTTP 404 Not Found.

No robots.txt file was found. This is not treated as permission to scrape other websites.

**Important:** This scraper is intended specifically for the Books to Scrape practice environment. Its implementation should not be reused against another website without first checking that site's rules, terms and applicable restrictions.

---

## ⚠️ Limitations

- The scraper intentionally collects only the first three catalogue pages.
- It is designed around the HTML structure of Books to Scrape.
- Cached pages may become outdated if the website changes.
- The project uses local JSON files rather than a database.
- It does not provide a graphical user interface or scheduled scraping.
- A successful run depends on the target website being accessible when uncached pages need to be downloaded.

---

## 🚀 Future Improvements

Possible extensions include:

- Exporting the collected records to CSV.
- Adding automated parser tests using saved HTML fixtures.
- Tracking changes in book prices between scraping runs.
- Introducing more detailed retry backoff and request logging.
- Building a small dashboard to explore the collected book data.
- Supporting additional catalogue pages through configurable settings.

---

## 👨‍💻 Author

**DataCrafter20**

Computer Science and Information Systems student at Rhodes University.

GitHub: [@DataCrafter20](https://github.com/DataCrafter20)

---

*Built as part of the FlyRank AI Backend Engineering internship — BE-05: The Polite Scraper.*

## BE-07: AI Book Classification API

### Overview
A focused FastAPI service that classifies books using Google Gemini and returns validated JSON. This extends the existing BE-05 Polite Scraper.

### Input
- title: Required, 1-300 characters.
- description: Optional, maximum 3000 characters.

### Output
- category: Fiction, Non-fiction, Science, History, Biography, Poetry, Children, Other, or Unsure.
- confidence: Number between 0 and 1.
- reason: Short explanation.

### Technology
Python 3.11, FastAPI, Pydantic, Google GenAI SDK, and Pytest.

### Configuration
Copy .env.example to .env and add your own Gemini API key. Never commit .env or expose API keys.

### Run the API
Install dependencies with: pip install -r requirements.txt
Start with: uvicorn api.main:app --reload

### Example request
POST http://127.0.0.1:8000/enrich

JSON body: {"title": "A Brief History of Time", "description": "A book about the universe."}

### Reliability
The API validates input and model output, allows one repair attempt, quarantines invalid output, records model usage, supports stub mode, and provides a model-disable setting.

### Evaluation
Evaluation date: 2026-12-11
Prompt version: book_classifier_v1
Cases: 8
Correct classifications: 8
Actual evaluation score: 100%

Run evaluations using: python evals/run_evals.py

### Tests
Run tests using: python -m pytest -v
Latest result: 10 passed.
