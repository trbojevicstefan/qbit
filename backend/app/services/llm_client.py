from __future__ import annotations

from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
import json

import httpx

from ..core.config import Settings
from ..models import InteractionRequest, OllamaModelInfo, OllamaModelsResponse, PetResponse, PetView
from .simulation import cap_response_to_level


def _load_text(path: Path, fallback: str) -> str:
    if not path.exists():
        return fallback
    return path.read_text(encoding="utf-8")


def _render_template(template: str, values: dict[str, str]) -> str:
    rendered = template
    for key, value in values.items():
        rendered = rendered.replace(f"{{{{{key}}}}}", value)
    return rendered


@lru_cache(maxsize=4)
def _load_runtime_schema(schema_path: str) -> dict[str, object]:
    return json.loads(Path(schema_path).read_text(encoding="utf-8-sig"))


def _validate_response_against_schema(settings: Settings, payload: object) -> None:
    schema = _load_runtime_schema(str(settings.schemas_dir / "pet_response.schema.json"))
    if not isinstance(payload, dict):
        raise ValueError("Model output must be a JSON object.")

    properties = schema.get("properties", {})
    if not isinstance(properties, dict):
        raise ValueError("Runtime schema is invalid.")

    required = schema.get("required", [])
    if not isinstance(required, list):
        raise ValueError("Runtime schema is invalid.")

    missing = [key for key in required if key not in payload]
    if missing:
        raise ValueError(f"Model output is missing keys: {', '.join(missing)}")

    if schema.get("additionalProperties") is False:
        extras = [key for key in payload if key not in properties]
        if extras:
            raise ValueError(f"Model output has unexpected keys: {', '.join(extras)}")

    for key, rule in properties.items():
        if key not in payload:
            continue
        value = payload[key]
        if not isinstance(rule, dict):
            continue
        if rule.get("type") == "string" and not isinstance(value, str):
            raise ValueError(f"Field '{key}' must be a string.")
        max_length = rule.get("maxLength")
        if isinstance(max_length, int) and isinstance(value, str) and len(value) > max_length:
            raise ValueError(f"Field '{key}' exceeds the max length of {max_length}.")
        enum = rule.get("enum")
        if isinstance(enum, list) and value not in enum:
            raise ValueError(f"Field '{key}' has an unsupported value: {value}")


def _write_failure_log(settings: Settings, *, model: str, stage: str, reason: str, content: str) -> None:
    settings.logs_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "model": model,
        "stage": stage,
        "reason": reason,
        "content": content,
    }
    with settings.llm_failure_log_path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(payload, ensure_ascii=True) + "\n")


def build_runtime_messages(settings: Settings, view: PetView, interaction: InteractionRequest) -> list[dict[str, str]]:
    system_prompt = _load_text(
        settings.prompts_dir / "system_prompt.md",
        "You are Byteling. Stay in character and return valid JSON only.",
    )
    developer_rules = _load_text(
        settings.prompts_dir / "developer_rules.md",
        "Return valid JSON only. No markdown.",
    )
    session_bootstrap = _load_text(settings.prompts_dir / "session_bootstrap.md", "")

    state = view.state
    bootstrap_values = {
        "pet_name": state.pet_name,
        "growth_stage": str(state.growth_stage.value),
        "level": str(state.level),
        "xp": str(state.xp),
        "player_name": state.player_name,
        "player_role": state.player_role,
        "business_role": state.business_role,
        "company_name": state.company_name,
        "project_name": state.project_name,
        "life_state": str(state.life_state.value),
        "hunger": str(state.hunger),
        "energy": str(state.energy),
        "hygiene": str(state.hygiene),
        "curiosity": str(state.curiosity),
        "mood": str(state.mood),
        "trust": str(state.trust),
        "health": str(state.health),
        "focus": str(state.focus),
        "coffee_tolerance": str(state.coffee_tolerance),
        "smoke_dependency": str(state.smoke_dependency),
        "dominant_need": str(view.derived.dominant_need.value),
        "care_status": view.derived.care_status,
        "attention_minutes": str(view.derived.attention_minutes),
        "craving_minutes": str(view.derived.craving_minutes),
        "is_hooked": str(view.derived.is_hooked).lower(),
        "current_room": state.current_room,
        "unlocked_skills": json.dumps(state.unlocked_skills, ensure_ascii=True),
        "unlocked_items": json.dumps(state.unlocked_items, ensure_ascii=True),
        "speech_word_limit": str(max(3, state.level * 3)),
        "memory_summary": state.memory_summary,
        "recent_events": json.dumps([event.model_dump(mode="json") for event in view.recent_events], ensure_ascii=True),
        "action_type": str(interaction.action_type.value),
        "item_id": interaction.item_id or "",
        "item_label": interaction.item_label or "",
        "interaction_text": interaction.interaction_text or "",
    }

    bootstrap_text = _render_template(session_bootstrap, bootstrap_values) if session_bootstrap else ""
    user_payload = json.dumps(
        {
            "state": state.model_dump(mode="json"),
            "derived": view.derived.model_dump(mode="json"),
            "interaction": interaction.model_dump(mode="json"),
        },
        ensure_ascii=True,
    )

    return [
        {"role": "system", "content": system_prompt},
        {"role": "system", "content": developer_rules},
        {"role": "system", "content": bootstrap_text},
        {"role": "user", "content": user_payload},
    ]


class OllamaClient:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    async def _request_chat(self, *, model: str, messages: list[dict[str, str]], word_limit: int) -> str | None:
        num_predict = 512 if model.endswith("-cloud") or "gpt-oss" in model else 220
        payload = {
            "model": model,
            "messages": messages,
            "stream": False,
            "format": "json",
            "think": False,
            "options": {
                "temperature": 0.45,
                "num_predict": max(num_predict, word_limit * 12),
            },
        }

        async with httpx.AsyncClient(base_url=self._settings.ollama_base_url.rstrip("/"), timeout=self._settings.ollama_timeout_seconds) as client:
            response = await client.post("/api/chat", json=payload)
            response.raise_for_status()
            data = response.json()

        message = data.get("message", {})
        content = message.get("content", "")
        if not isinstance(content, str) or not content.strip():
            return None
        return content

    def _validate_content(self, *, model: str, content: str, level: int) -> PetResponse:
        try:
            parsed = json.loads(content)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Response was not valid JSON: {exc}") from exc

        _validate_response_against_schema(self._settings, parsed)
        try:
            return cap_response_to_level(PetResponse.model_validate(parsed), level)
        except Exception as exc:  # pragma: no cover - Pydantic exposes multiple concrete exceptions here
            raise ValueError(f"Response did not match the PetResponse contract: {exc}") from exc

    async def generate(self, view: PetView, interaction: InteractionRequest, model: str | None = None, force: bool = False) -> PetResponse | None:
        if not self._settings.ollama_enabled and not force:
            return None

        selected_model = (model or self._settings.ollama_model).strip()
        if not selected_model:
            return None

        messages = build_runtime_messages(self._settings, view, interaction)
        word_limit = max(3, view.state.level * 3)

        try:
            first_content = await self._request_chat(model=selected_model, messages=messages, word_limit=word_limit)
        except httpx.HTTPError:
            return None

        if first_content is None:
            return None

        try:
            return self._validate_content(model=selected_model, content=first_content, level=view.state.level)
        except ValueError as exc:
            _write_failure_log(
                self._settings,
                model=selected_model,
                stage="initial",
                reason=str(exc),
                content=first_content,
            )

        repair_messages = [
            *messages,
            {
                "role": "system",
                "content": "Repair the previous answer so it becomes valid JSON for the runtime schema. Output JSON only, with no markdown and no explanations.",
            },
            {
                "role": "user",
                "content": json.dumps(
                    {
                        "invalid_response": first_content,
                        "instruction": "Return a corrected JSON object with the same intent but valid enum values, required keys, and short stage-appropriate speech.",
                    },
                    ensure_ascii=True,
                ),
            },
        ]

        try:
            repaired_content = await self._request_chat(model=selected_model, messages=repair_messages, word_limit=word_limit)
        except httpx.HTTPError:
            return None

        if repaired_content is None:
            return None

        try:
            return self._validate_content(model=selected_model, content=repaired_content, level=view.state.level)
        except ValueError as exc:
            _write_failure_log(
                self._settings,
                model=selected_model,
                stage="repair",
                reason=str(exc),
                content=repaired_content,
            )
            return None


async def try_generate_runtime_response(
    settings: Settings,
    view: PetView,
    interaction: InteractionRequest,
    model: str | None = None,
    force: bool = False,
) -> PetResponse | None:
    return await OllamaClient(settings).generate(view, interaction, model=model, force=force)


def _model_source(raw: dict[str, object]) -> str:
    if raw.get("remote_model") or raw.get("remote_host"):
        return "cloud"
    name = str(raw.get("name") or raw.get("model") or "")
    return "cloud" if name.endswith("-cloud") else "local"


async def list_ollama_models(settings: Settings) -> OllamaModelsResponse:
    try:
        async with httpx.AsyncClient(base_url=settings.ollama_base_url.rstrip("/"), timeout=5.0) as client:
            response = await client.get("/api/tags")
            response.raise_for_status()
            data = response.json()
    except httpx.HTTPError as exc:
        return OllamaModelsResponse(default_model=settings.ollama_model, ok=False, error=str(exc))

    models: list[OllamaModelInfo] = []
    for raw_model in data.get("models", []):
        if not isinstance(raw_model, dict):
            continue
        name = raw_model.get("name") or raw_model.get("model")
        if not isinstance(name, str) or not name.strip():
            continue
        details = raw_model.get("details") if isinstance(raw_model.get("details"), dict) else {}
        size = raw_model.get("size")
        remote_host = raw_model.get("remote_host")
        models.append(
            OllamaModelInfo(
                name=name,
                source=_model_source(raw_model),  # type: ignore[arg-type]
                family=details.get("family") if isinstance(details.get("family"), str) else None,
                parameter_size=details.get("parameter_size") if isinstance(details.get("parameter_size"), str) else None,
                quantization_level=details.get("quantization_level") if isinstance(details.get("quantization_level"), str) else None,
                size_bytes=size if isinstance(size, int) else None,
                remote_host=remote_host if isinstance(remote_host, str) else None,
            )
        )

    return OllamaModelsResponse(default_model=settings.ollama_model, models=models)
