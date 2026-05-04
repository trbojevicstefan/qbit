from __future__ import annotations

import asyncio
import json
from pathlib import Path

from app.core.config import Settings
from app.models import ActionType, InteractionRequest
from app.services.llm_client import OllamaClient
from app.services.simulation import build_state_view, create_default_record


def make_settings(tmp_path: Path) -> Settings:
    repo_root = Path(__file__).resolve().parents[2]
    data_dir = tmp_path / "data"
    return Settings(
        repo_root=repo_root,
        data_dir=data_dir,
        saves_dir=data_dir / "saves",
        backups_dir=data_dir / "backups",
        logs_dir=data_dir / "logs",
        storage_path=data_dir / "saves" / "pet_record.json",
        prompts_dir=repo_root / "prompts",
        schemas_dir=repo_root / "schemas",
        llm_failure_log_path=data_dir / "logs" / "llm_runtime_failures.jsonl",
        ollama_base_url="http://127.0.0.1:9",
        ollama_model="hatchling-qwen:latest",
        ollama_enabled=True,
        ollama_timeout_seconds=0.01,
        cors_origins=[],
        experimental_growth=False,
        legacy_rituals=False,
    )


def test_generate_repairs_invalid_response_and_logs_first_failure(tmp_path: Path, monkeypatch) -> None:
    settings = make_settings(tmp_path)
    client = OllamaClient(settings)
    view = build_state_view(create_default_record("Byteling", "Stefan"))
    interaction = InteractionRequest(action_type=ActionType.talk, interaction_text="Hello there.")

    responses = iter(
        [
            json.dumps(
                {
                    "speech": "Hello there.",
                    "emotion": "happy",
                    "animation": "teach",
                    "intent": "idle",
                    "need_hint": "none",
                    "memory_note": "Invalid animation came back.",
                    "safe_state_comment": "ok",
                }
            ),
            json.dumps(
                {
                    "speech": "Hello there.",
                    "emotion": "happy",
                    "animation": "talk",
                    "intent": "idle",
                    "need_hint": "none",
                    "memory_note": "Recovered after validation.",
                    "safe_state_comment": "ok",
                }
            ),
        ]
    )

    async def fake_request_chat(*, model: str, messages: list[dict[str, str]], word_limit: int) -> str:
        return next(responses)

    monkeypatch.setattr(client, "_request_chat", fake_request_chat)

    result = asyncio.run(client.generate(view, interaction))

    assert result is not None
    assert result.animation.value == "talk"
    assert settings.llm_failure_log_path.exists()

    log_lines = settings.llm_failure_log_path.read_text(encoding="utf-8").strip().splitlines()
    assert len(log_lines) == 1
    payload = json.loads(log_lines[0])
    assert payload["stage"] == "initial"
    assert payload["model"] == "hatchling-qwen:latest"


def test_generate_returns_none_after_failed_repair_and_logs_both_attempts(tmp_path: Path, monkeypatch) -> None:
    settings = make_settings(tmp_path)
    client = OllamaClient(settings)
    view = build_state_view(create_default_record("Byteling", "Stefan"))
    interaction = InteractionRequest(action_type=ActionType.talk, interaction_text="Hello there.")

    responses = iter(
        [
            json.dumps(
                {
                    "speech": "Hello there.",
                    "emotion": "happy",
                    "animation": "teach",
                    "intent": "idle",
                    "need_hint": "none",
                    "memory_note": "Bad animation.",
                    "safe_state_comment": "ok",
                }
            ),
            json.dumps(
                {
                    "speech": "Hello there.",
                    "emotion": "happy",
                    "animation": "still_bad",
                    "intent": "idle",
                    "need_hint": "none",
                    "memory_note": "Repair still invalid.",
                    "safe_state_comment": "ok",
                }
            ),
        ]
    )

    async def fake_request_chat(*, model: str, messages: list[dict[str, str]], word_limit: int) -> str:
        return next(responses)

    monkeypatch.setattr(client, "_request_chat", fake_request_chat)

    result = asyncio.run(client.generate(view, interaction))

    assert result is None
    log_lines = settings.llm_failure_log_path.read_text(encoding="utf-8").strip().splitlines()
    assert len(log_lines) == 2
    first_payload = json.loads(log_lines[0])
    second_payload = json.loads(log_lines[1])
    assert first_payload["stage"] == "initial"
    assert second_payload["stage"] == "repair"
