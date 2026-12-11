import json
import os
import sys
from pathlib import Path

# Add the main project folder so Python can find the api package.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from dotenv import load_dotenv
load_dotenv(PROJECT_ROOT / ".env")

from fastapi.testclient import TestClient
from api.main import app


def run_evaluations():
    # Load the eight labelled evaluation cases.
    cases_path = PROJECT_ROOT / "evals" / "cases.json"

    with cases_path.open("r", encoding="utf-8-sig") as file:
        cases = json.load(file)

    # Evaluations must use the real model, not the stub.
    if os.getenv("LLM_ENABLED", "true").lower() != "true":
        print("Evaluations stopped: LLM_ENABLED must be true.")
        return

    if os.getenv("LLM_STUB", "1") == "1":
        print("Evaluations stopped: set LLM_STUB=0 in .env.")
        return

    client = TestClient(app)
    matches = 0
    total = len(cases)

    print("\nBOOK CLASSIFIER EVALUATION")
    print("--------------------------")

    for case in cases:
        response = client.post(
            "/enrich",
            json={
                "title": case["title"],
                "description": case["description"],
            },
        )

        expected = case["expected_category"]
        actual = (
            response.json()["category"]
            if response.status_code == 200
            else f"ERROR ({response.status_code})"
        )

        passed = actual == expected

        if passed:
            matches += 1

        print(f"\nCase {case['id']}: {case['title']}")
        print(f"Expected: {expected}")
        print(f"Actual:   {actual}")
        print(f"Result:   {'PASS' if passed else 'FAIL'}")

    score = (matches / total) * 100 if total else 0

    print("\n--------------------------")
    print(f"Matches: {matches}/{total}")
    print(f"Evaluation score: {score:.1f}%")
    print(f"Prompt version: {os.getenv('PROMPT_VERSION', 'book_classifier_v1')}")


if __name__ == "__main__":
    run_evaluations()
