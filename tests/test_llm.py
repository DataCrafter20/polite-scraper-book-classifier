import json

import pytest

import api.llm as llm


def test_invalid_response_is_repaired(monkeypatch):
    # Simulate an invalid first response followed by valid JSON.
    responses = [
        '{"category": "Invalid category", "confidence": 0.9, "reason": "Test"}',
        '{"category": "Science", "confidence": 0.95, "reason": "Scientific subject."}',
    ]

    repair_counts = []

    def fake_call_gemini(client, model, prompt, user_input, repair_count):
        repair_counts.append(repair_count)
        return responses.pop(0)

    monkeypatch.setattr(llm, "create_client", lambda: object())
    monkeypatch.setattr(llm, "load_prompt", lambda: "Test prompt")
    monkeypatch.setattr(llm, "call_gemini", fake_call_gemini)

    result = llm.classify_book("A Brief History of Time", "")

    assert result.category.value == "Science"
    assert result.confidence == 0.95
    assert repair_counts == [0, 1]


def test_invalid_response_after_repair_is_quarantined(monkeypatch, tmp_path):
    # Simulate two invalid responses.
    responses = [
        '{"category": "Invalid", "confidence": 0.9, "reason": "Test"}',
        '{"category": "Still invalid", "confidence": 0.9, "reason": "Test"}',
    ]

    repair_counts = []

    def fake_call_gemini(client, model, prompt, user_input, repair_count):
        repair_counts.append(repair_count)
        return responses.pop(0)

    monkeypatch.setattr(llm, "create_client", lambda: object())
    monkeypatch.setattr(llm, "load_prompt", lambda: "Test prompt")
    monkeypatch.setattr(llm, "call_gemini", fake_call_gemini)
    monkeypatch.setattr(llm, "LOG_DIR", tmp_path)

    with pytest.raises(llm.InvalidModelOutputError):
        llm.classify_book("Unknown Book", "Unknown description")

    assert repair_counts == [0, 1]

    quarantine_file = tmp_path / "quarantine.jsonl"
    assert quarantine_file.exists()

    record = json.loads(quarantine_file.read_text(encoding="utf-8"))

    assert len(record["raw_model_outputs"]) == 2
    assert record["input"]["title"] == "Unknown Book"
